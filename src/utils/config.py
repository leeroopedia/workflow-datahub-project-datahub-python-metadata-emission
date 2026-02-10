"""Configuration loading from YAML files and environment variables.

Supports loading emitter and metadata configuration from YAML files,
with environment variable overrides for sensitive values like tokens.
"""

import logging
import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional

import yaml

logger = logging.getLogger(__name__)

# Environment variable names
ENV_GMS_SERVER = "DATAHUB_GMS_URL"
ENV_GMS_TOKEN = "DATAHUB_GMS_TOKEN"
ENV_KAFKA_BOOTSTRAP = "DATAHUB_KAFKA_BOOTSTRAP"
ENV_SCHEMA_REGISTRY = "DATAHUB_SCHEMA_REGISTRY_URL"


@dataclass
class RestEmitterConfig:
    """Configuration for the REST emitter."""

    gms_server: str = "http://localhost:8080"
    token: Optional[str] = None
    timeout_sec: Optional[float] = None
    retry_max_times: Optional[int] = None
    disable_ssl_verification: bool = False


@dataclass
class KafkaEmitterConfig:
    """Configuration for the Kafka emitter."""

    bootstrap_servers: str = "localhost:9092"
    schema_registry_url: str = "http://localhost:8081"
    topic_routes: Dict[str, str] = field(default_factory=lambda: {
        "MetadataChangeEvent": "MetadataChangeEvent_v4",
        "MetadataChangeProposal": "MetadataChangeProposal_v1",
    })


@dataclass
class DatasetConfig:
    """Configuration for a dataset to emit metadata for."""

    platform: str = ""
    name: str = ""
    env: str = "PROD"
    platform_instance: Optional[str] = None
    description: Optional[str] = None
    custom_properties: Dict[str, str] = field(default_factory=dict)
    owners: List[str] = field(default_factory=list)
    tags: List[str] = field(default_factory=list)
    glossary_terms: List[str] = field(default_factory=list)
    schema_fields: List[Dict[str, str]] = field(default_factory=list)


@dataclass
class EmissionConfig:
    """Top-level configuration for a metadata emission run."""

    emitter_type: str = "rest"
    rest: RestEmitterConfig = field(default_factory=RestEmitterConfig)
    kafka: KafkaEmitterConfig = field(default_factory=KafkaEmitterConfig)
    datasets: List[DatasetConfig] = field(default_factory=list)


def load_config(config_path: str) -> EmissionConfig:
    """Load emission configuration from a YAML file.

    Environment variables override YAML values for sensitive fields:
    - DATAHUB_GMS_URL overrides rest.gms_server
    - DATAHUB_GMS_TOKEN overrides rest.token
    - DATAHUB_KAFKA_BOOTSTRAP overrides kafka.bootstrap_servers
    - DATAHUB_SCHEMA_REGISTRY_URL overrides kafka.schema_registry_url

    Args:
        config_path: Path to the YAML configuration file.

    Returns:
        Parsed EmissionConfig.

    Raises:
        FileNotFoundError: If the config file doesn't exist.
        yaml.YAMLError: If the YAML is malformed.
    """
    path = Path(config_path)
    if not path.exists():
        raise FileNotFoundError(f"Config file not found: {config_path}")

    with open(path) as f:
        raw: Dict[str, Any] = yaml.safe_load(f) or {}

    config = EmissionConfig()

    # Emitter type
    config.emitter_type = raw.get("emitter_type", "rest")

    # REST config
    rest_raw = raw.get("rest", {})
    config.rest = RestEmitterConfig(
        gms_server=os.environ.get(ENV_GMS_SERVER, rest_raw.get("gms_server", "http://localhost:8080")),
        token=os.environ.get(ENV_GMS_TOKEN, rest_raw.get("token")),
        timeout_sec=rest_raw.get("timeout_sec"),
        retry_max_times=rest_raw.get("retry_max_times"),
        disable_ssl_verification=rest_raw.get("disable_ssl_verification", False),
    )

    # Kafka config
    kafka_raw = raw.get("kafka", {})
    config.kafka = KafkaEmitterConfig(
        bootstrap_servers=os.environ.get(
            ENV_KAFKA_BOOTSTRAP,
            kafka_raw.get("bootstrap_servers", "localhost:9092"),
        ),
        schema_registry_url=os.environ.get(
            ENV_SCHEMA_REGISTRY,
            kafka_raw.get("schema_registry_url", "http://localhost:8081"),
        ),
        topic_routes=kafka_raw.get("topic_routes", KafkaEmitterConfig().topic_routes),
    )

    # Dataset configs
    for ds_raw in raw.get("datasets", []):
        dataset = DatasetConfig(
            platform=ds_raw.get("platform", ""),
            name=ds_raw.get("name", ""),
            env=ds_raw.get("env", "PROD"),
            platform_instance=ds_raw.get("platform_instance"),
            description=ds_raw.get("description"),
            custom_properties=ds_raw.get("custom_properties", {}),
            owners=ds_raw.get("owners", []),
            tags=ds_raw.get("tags", []),
            glossary_terms=ds_raw.get("glossary_terms", []),
            schema_fields=ds_raw.get("schema_fields", []),
        )
        config.datasets.append(dataset)

    logger.info(
        "Loaded config: emitter=%s datasets=%d",
        config.emitter_type,
        len(config.datasets),
    )
    return config
