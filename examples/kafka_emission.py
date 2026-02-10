#!/usr/bin/env python3
"""Example: emit metadata via Kafka for asynchronous, decoupled delivery.

Demonstrates using the Kafka emitter when you need higher throughput
or want to decouple from DataHub server availability.

Prerequisites:
    pip install 'acryl-datahub[datahub-kafka]'
    # Kafka broker at localhost:9092
    # Schema Registry at http://localhost:8081
"""

from typing import Optional

from datahub.emitter.kafka_emitter import DatahubKafkaEmitter, KafkaEmitterConfig
from datahub.emitter.mce_builder import make_dataset_urn
from datahub.emitter.mcp import MetadataChangeProposalWrapper
from datahub.configuration.kafka import KafkaProducerConnectionConfig
from datahub.metadata.schema_classes import DatasetPropertiesClass


def on_emit_result(exception: Optional[Exception], message: str) -> None:
    """Callback invoked for each emitted message."""
    if exception:
        print(f"FAILED: {exception} - {message}")
    else:
        print(f"SUCCESS: {message}")


def main() -> None:
    # Configure the Kafka emitter
    config = KafkaEmitterConfig(
        connection=KafkaProducerConnectionConfig(
            bootstrap="localhost:9092",
            schema_registry_url="http://localhost:8081",
        ),
    )
    emitter = DatahubKafkaEmitter(config)

    # Create several datasets to emit
    datasets = [
        ("snowflake", "analytics.events", "User interaction events"),
        ("snowflake", "analytics.sessions", "User session aggregates"),
        ("snowflake", "analytics.conversions", "Conversion funnel metrics"),
    ]

    for platform, name, description in datasets:
        dataset_urn = make_dataset_urn(platform, name, "PROD")
        properties = DatasetPropertiesClass(
            name=name.split(".")[-1],
            description=description,
        )
        mcp = MetadataChangeProposalWrapper(
            entityUrn=dataset_urn,
            aspect=properties,
        )

        # Emit asynchronously with callback
        emitter.emit(mcp, callback=on_emit_result)
        print(f"Submitted: {name}")

    # Flush to ensure all messages are delivered
    print("\nFlushing Kafka producer...")
    emitter.flush()
    print("All messages delivered.")


if __name__ == "__main__":
    main()
