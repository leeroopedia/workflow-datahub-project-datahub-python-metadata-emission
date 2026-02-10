"""REST emitter wrapper for synchronous metadata emission to DataHub GMS.

Uses the DataHub REST API (HTTP POST) to emit MetadataChangeProposals.
This transport provides synchronous acknowledgment and is the simplest
way to push metadata to DataHub.
"""

import logging
from typing import Dict, List, Optional, Union

from datahub.emitter.mcp import MetadataChangeProposalWrapper
from datahub.emitter.rest_emitter import DataHubRestEmitter

logger = logging.getLogger(__name__)


def create_rest_emitter(
    gms_server: str,
    token: Optional[str] = None,
    timeout_sec: Optional[float] = None,
    retry_max_times: Optional[int] = None,
    extra_headers: Optional[Dict[str, str]] = None,
    disable_ssl_verification: bool = False,
) -> DataHubRestEmitter:
    """Create and configure a REST emitter instance.

    Args:
        gms_server: GMS endpoint URL (e.g., "http://localhost:8080").
        token: Personal Access Token for authentication.
        timeout_sec: Request timeout in seconds. Defaults to 30s internally.
        retry_max_times: Maximum retry attempts for failed requests.
        extra_headers: Additional HTTP headers to include in requests.
        disable_ssl_verification: Skip SSL certificate verification.

    Returns:
        Configured DataHubRestEmitter ready for emission.

    Raises:
        ConnectionError: If the GMS server is unreachable.
    """
    emitter = DataHubRestEmitter(
        gms_server=gms_server,
        token=token,
        timeout_sec=timeout_sec,
        retry_max_times=retry_max_times,
        extra_headers=extra_headers,
        disable_ssl_verification=disable_ssl_verification,
    )
    logger.info("Created REST emitter targeting %s", gms_server)
    return emitter


def emit_mcps_via_rest(
    emitter: DataHubRestEmitter,
    mcps: List[MetadataChangeProposalWrapper],
    test_connection_first: bool = True,
) -> int:
    """Emit a batch of MetadataChangeProposals via REST.

    Args:
        emitter: Configured REST emitter instance.
        mcps: List of MetadataChangeProposalWrapper objects to emit.
        test_connection_first: Whether to verify connectivity before emitting.

    Returns:
        Number of MCPs successfully emitted.
    """
    if test_connection_first:
        logger.info("Testing connection to DataHub GMS...")
        emitter.test_connection()
        logger.info("Connection verified.")

    emitted_count = 0
    for mcp in mcps:
        try:
            emitter.emit(mcp)
            emitted_count += 1
            logger.debug(
                "Emitted MCP for entity=%s aspect=%s",
                mcp.entityUrn,
                mcp.aspectName,
            )
        except Exception:
            logger.exception(
                "Failed to emit MCP for entity=%s aspect=%s",
                mcp.entityUrn,
                mcp.aspectName,
            )
            raise

    logger.info("Successfully emitted %d/%d MCPs via REST", emitted_count, len(mcps))
    return emitted_count
