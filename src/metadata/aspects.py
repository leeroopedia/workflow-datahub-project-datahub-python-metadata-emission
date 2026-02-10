"""Aspect construction helpers for building metadata payloads.

Aspects are the metadata facets attached to DataHub entities. This module
provides factory functions to create common aspect types like ownership,
tags, schema metadata, and dataset properties.
"""

import logging
from typing import Dict, List, Optional, Union

from datahub.emitter.mce_builder import (
    make_global_tag_aspect_with_tag_list,
    make_ownership_aspect_from_urn_list,
    make_user_urn,
)
from datahub.metadata.schema_classes import (
    BooleanTypeClass,
    DatasetPropertiesClass,
    GlossaryTermAssociationClass,
    GlossaryTermsClass,
    MySqlDDLClass,
    NumberTypeClass,
    OtherSchemaClass,
    OwnershipTypeClass,
    SchemaFieldClass,
    SchemaFieldDataTypeClass,
    SchemaMetadataClass,
    StringTypeClass,
)

logger = logging.getLogger(__name__)


# Mapping from simple type names to DataHub type classes
_FIELD_TYPE_MAP = {
    "string": StringTypeClass,
    "number": NumberTypeClass,
    "boolean": BooleanTypeClass,
}


def build_dataset_properties(
    name: Optional[str] = None,
    description: Optional[str] = None,
    custom_properties: Optional[Dict[str, str]] = None,
    external_url: Optional[str] = None,
    qualified_name: Optional[str] = None,
) -> DatasetPropertiesClass:
    """Build a DatasetProperties aspect.

    Args:
        name: Human-readable display name for the dataset.
        description: Markdown description of the dataset.
        custom_properties: Arbitrary key-value metadata pairs.
        external_url: Link to the dataset in its source system.
        qualified_name: Fully qualified name in the source system.

    Returns:
        DatasetPropertiesClass instance ready for MCP wrapping.
    """
    props = DatasetPropertiesClass(
        name=name,
        description=description,
        customProperties=custom_properties or {},
        externalUrl=external_url,
        qualifiedName=qualified_name,
    )
    logger.debug("Built DatasetProperties: name=%s", name)
    return props


def build_ownership(
    owner_urns: List[str],
    owner_type: Union[str, OwnershipTypeClass] = OwnershipTypeClass.DATAOWNER,
    source_type: Optional[str] = None,
) -> "OwnershipClass":
    """Build an Ownership aspect from a list of owner URNs.

    Owner URNs can be user URNs (urn:li:corpuser:alice) or group URNs
    (urn:li:corpGroup:data-team). Plain usernames are auto-converted
    to corpuser URNs.

    Args:
        owner_urns: List of owner URN strings or plain usernames.
        owner_type: Type of ownership (DATAOWNER, PRODUCER, CONSUMER, etc.).
        source_type: Source of ownership info (e.g., "FILE", "SERVICE").

    Returns:
        OwnershipClass instance ready for MCP wrapping.
    """
    # Auto-convert plain usernames to URNs
    resolved_urns = []
    for urn in owner_urns:
        if not urn.startswith("urn:li:"):
            resolved_urns.append(make_user_urn(urn))
        else:
            resolved_urns.append(urn)

    ownership = make_ownership_aspect_from_urn_list(
        owner_urns=resolved_urns,
        source_type=source_type,
        owner_type=owner_type,
    )
    logger.debug("Built Ownership with %d owners", len(resolved_urns))
    return ownership


def build_global_tags(tags: List[str]) -> "GlobalTagsClass":
    """Build a GlobalTags aspect from a list of tag names.

    Tag names are automatically converted to tag URNs if not already
    in URN format.

    Args:
        tags: List of tag names (e.g., ["PII", "Finance"]).

    Returns:
        GlobalTagsClass instance ready for MCP wrapping.
    """
    aspect = make_global_tag_aspect_with_tag_list(tags)
    logger.debug("Built GlobalTags with %d tags", len(tags))
    return aspect


def build_glossary_terms(term_urns: List[str]) -> GlossaryTermsClass:
    """Build a GlossaryTerms aspect from a list of term URNs.

    Args:
        term_urns: List of glossary term URN strings
            (e.g., ["urn:li:glossaryTerm:PII", "urn:li:glossaryTerm:Sensitive"]).

    Returns:
        GlossaryTermsClass instance ready for MCP wrapping.
    """
    terms = GlossaryTermsClass(
        terms=[GlossaryTermAssociationClass(urn=urn) for urn in term_urns],
        auditStamp=None,
    )
    logger.debug("Built GlossaryTerms with %d terms", len(term_urns))
    return terms


def build_schema_metadata(
    platform: str,
    schema_name: str,
    fields: List[Dict[str, str]],
    platform_schema: Optional[str] = None,
) -> SchemaMetadataClass:
    """Build a SchemaMetadata aspect describing a dataset's schema.

    Each field dict should have keys: "name", "type", and optionally "description".
    Supported types: "string", "number", "boolean". Unrecognized types default
    to StringTypeClass.

    Args:
        platform: Data platform name (e.g., "snowflake", "mysql").
        schema_name: Name of the schema (e.g., table name or file path).
        fields: List of field definitions, each a dict with "name", "type",
            and optional "description".
        platform_schema: Optional raw DDL or schema text.

    Returns:
        SchemaMetadataClass instance ready for MCP wrapping.

    Example:
        >>> build_schema_metadata(
        ...     platform="mysql",
        ...     schema_name="users",
        ...     fields=[
        ...         {"name": "id", "type": "number", "description": "Primary key"},
        ...         {"name": "email", "type": "string", "description": "User email"},
        ...         {"name": "active", "type": "boolean"},
        ...     ],
        ... )
    """
    schema_fields = []
    for field_def in fields:
        field_name = field_def["name"]
        field_type_name = field_def.get("type", "string")
        field_description = field_def.get("description", "")

        type_class = _FIELD_TYPE_MAP.get(field_type_name, StringTypeClass)

        schema_fields.append(
            SchemaFieldClass(
                fieldPath=field_name,
                type=SchemaFieldDataTypeClass(type=type_class()),
                nativeDataType=field_type_name,
                description=field_description,
            )
        )

    schema = SchemaMetadataClass(
        schemaName=schema_name,
        platform=f"urn:li:dataPlatform:{platform}",
        version=0,
        hash="",
        platformSchema=OtherSchemaClass(rawSchema=platform_schema or ""),
        fields=schema_fields,
    )
    logger.debug(
        "Built SchemaMetadata: schema=%s fields=%d", schema_name, len(schema_fields)
    )
    return schema
