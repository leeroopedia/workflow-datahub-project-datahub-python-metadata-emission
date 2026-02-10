"""MetadataChangeProposal construction and batch creation.

MCPs are the standard envelope for all metadata changes in DataHub.
This module provides helpers to create individual MCPs and batches
of MCPs for a single entity.
"""

import logging
from typing import List, Optional, Sequence, Union

from datahub.emitter.mcp import MetadataChangeProposalWrapper
from datahub.metadata.schema_classes import ChangeTypeClass

logger = logging.getLogger(__name__)

# Type alias for aspect objects
Aspect = object


def create_mcp(
    entity_urn: str,
    aspect: Aspect,
    change_type: Union[str, ChangeTypeClass] = ChangeTypeClass.UPSERT,
) -> MetadataChangeProposalWrapper:
    """Create a single MetadataChangeProposalWrapper.

    The entity type and aspect name are automatically inferred from
    the URN and aspect class.

    Args:
        entity_urn: Target entity URN (e.g., "urn:li:dataset:(...)").
        aspect: Aspect instance to upsert (e.g., DatasetPropertiesClass).
        change_type: Type of change. Defaults to UPSERT.

    Returns:
        MetadataChangeProposalWrapper ready for emission.

    Example:
        >>> from datahub.metadata.schema_classes import DatasetPropertiesClass
        >>> props = DatasetPropertiesClass(name="My Dataset")
        >>> mcp = create_mcp("urn:li:dataset:(...)", props)
    """
    mcp = MetadataChangeProposalWrapper(
        entityUrn=entity_urn,
        aspect=aspect,
        changeType=change_type,
    )
    logger.debug(
        "Created MCP: entity=%s aspect=%s change=%s",
        entity_urn,
        mcp.aspectName,
        change_type,
    )
    return mcp


def create_mcps_for_entity(
    entity_urn: str,
    aspects: Sequence[Optional[Aspect]],
    change_type: Union[str, ChangeTypeClass] = ChangeTypeClass.UPSERT,
) -> List[MetadataChangeProposalWrapper]:
    """Create multiple MCPs for a single entity, one per aspect.

    None values in the aspects list are silently skipped, making it
    convenient to conditionally include aspects.

    Args:
        entity_urn: Target entity URN.
        aspects: Sequence of aspect instances. None values are filtered out.
        change_type: Type of change for all MCPs. Defaults to UPSERT.

    Returns:
        List of MetadataChangeProposalWrapper objects.

    Example:
        >>> mcps = create_mcps_for_entity(
        ...     entity_urn="urn:li:dataset:(...)",
        ...     aspects=[
        ...         DatasetPropertiesClass(name="My Dataset"),
        ...         build_ownership(["alice"]),
        ...         None,  # skipped
        ...     ],
        ... )
    """
    mcps = []
    for aspect in aspects:
        if aspect is not None:
            mcps.append(
                create_mcp(
                    entity_urn=entity_urn,
                    aspect=aspect,
                    change_type=change_type,
                )
            )

    logger.debug(
        "Created %d MCPs for entity=%s (from %d aspect candidates)",
        len(mcps),
        entity_urn,
        len(aspects),
    )
    return mcps
