"""Kafka emitter wrapper for asynchronous metadata emission to DataHub.

Uses Kafka topics to publish MetadataChangeProposals as Avro-serialized
messages. This transport decouples the producer from DataHub server
availability and supports higher throughput than REST.
"""

import logging
from typing import Callable, Dict, List, Optional

from datahub.emitter.kafka_emitter import DatahubKafkaEmitter, KafkaEmitterConfig
from datahub.emitter.mcp import MetadataChangeProposalWrapper

logger = logging.getLogger(__name__)

# Default Kafka topic routing
DEFAULT_TOPIC_ROUTES: Dict[str, str] = {
    "MetadataChangeEvent": "MetadataChangeEvent_v4",
    "MetadataChangeProposal": "MetadataChangeProposal_v1",
}


def create_kafka_emitter(
    bootstrap_servers: str = "localhost:9092",
    schema_registry_url: str = "http://localhost:8081",
    topic_routes: Optional[Dict[str, str]] = None,
) -> DatahubKafkaEmitter:
    """Create and configure a Kafka emitter instance.

    Args:
        bootstrap_servers: Kafka broker address(es), comma-separated.
        schema_registry_url: Confluent Schema Registry URL for Avro schemas.
        topic_routes: Custom topic routing overrides. Defaults to standard
            DataHub topic names (MetadataChangeEvent_v4, MetadataChangeProposal_v1).

    Returns:
        Configured DatahubKafkaEmitter ready for emission.
    """
    from datahub.configuration.kafka import KafkaProducerConnectionConfig

    connection_config = KafkaProducerConnectionConfig(
        bootstrap=bootstrap_servers,
        schema_registry_url=schema_registry_url,
    )

    config = KafkaEmitterConfig(
        connection=connection_config,
        topic_routes=topic_routes or DEFAULT_TOPIC_ROUTES,
    )

    emitter = DatahubKafkaEmitter(config)
    logger.info(
        "Created Kafka emitter targeting bootstrap=%s schema_registry=%s",
        bootstrap_servers,
        schema_registry_url,
    )
    return emitter


def _default_callback(exception: Optional[Exception], message: str) -> None:
    """Default callback for Kafka emission results."""
    if exception:
        logger.error("Kafka emit failed: %s - %s", exception, message)
    else:
        logger.debug("Kafka emit succeeded: %s", message)


def emit_mcps_via_kafka(
    emitter: DatahubKafkaEmitter,
    mcps: List[MetadataChangeProposalWrapper],
    callback: Optional[Callable[[Optional[Exception], str], None]] = None,
    flush_after: bool = True,
) -> int:
    """Emit a batch of MetadataChangeProposals via Kafka.

    Kafka emission is asynchronous. Each MCP is buffered by the Kafka producer
    and delivered in the background. Call flush() to block until all buffered
    messages have been delivered.

    Args:
        emitter: Configured Kafka emitter instance.
        mcps: List of MetadataChangeProposalWrapper objects to emit.
        callback: Optional callback invoked per message with (exception, message).
            Uses a default logging callback if not provided.
        flush_after: Whether to flush the producer after emitting all MCPs.

    Returns:
        Number of MCPs submitted to the Kafka producer.
    """
    cb = callback or _default_callback
    submitted_count = 0

    for mcp in mcps:
        try:
            emitter.emit(mcp, callback=cb)
            submitted_count += 1
            logger.debug(
                "Submitted MCP to Kafka for entity=%s aspect=%s",
                mcp.entityUrn,
                mcp.aspectName,
            )
        except Exception:
            logger.exception(
                "Failed to submit MCP to Kafka for entity=%s aspect=%s",
                mcp.entityUrn,
                mcp.aspectName,
            )
            raise

    if flush_after:
        logger.info("Flushing Kafka producer...")
        emitter.flush()
        logger.info("Kafka producer flushed.")

    logger.info(
        "Submitted %d/%d MCPs to Kafka", submitted_count, len(mcps)
    )
    return submitted_count
