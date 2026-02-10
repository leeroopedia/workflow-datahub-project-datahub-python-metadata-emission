#!/usr/bin/env python3
"""Emit dataset metadata to DataHub from a YAML configuration file.

This is the main entry point for the metadata emission workflow. It reads
a configuration file defining datasets and their metadata, constructs the
appropriate MCPs, and emits them via REST or Kafka.

Usage:
    python scripts/emit_metadata.py --config config/example.yaml
    python scripts/emit_metadata.py --config config/example.yaml --emitter kafka
    python scripts/emit_metadata.py --config config/example.yaml --dry-run
    python scripts/emit_metadata.py --help
"""

import argparse
import json
import logging
import sys
from pathlib import Path
from typing import List

# Allow running from repo root
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from datahub.emitter.mcp import MetadataChangeProposalWrapper

from src.emitters.rest import create_rest_emitter, emit_mcps_via_rest
from src.emitters.kafka import create_kafka_emitter, emit_mcps_via_kafka
from src.metadata.urns import DatasetUrnBuilder
from src.metadata.aspects import (
    build_dataset_properties,
    build_global_tags,
    build_glossary_terms,
    build_ownership,
    build_schema_metadata,
)
from src.metadata.proposals import create_mcps_for_entity
from src.utils.config import DatasetConfig, EmissionConfig, load_config

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger(__name__)


def build_mcps_for_dataset(dataset: DatasetConfig) -> List[MetadataChangeProposalWrapper]:
    """Build all MCPs for a single dataset configuration."""
    urn = DatasetUrnBuilder(
        platform=dataset.platform,
        name=dataset.name,
        env=dataset.env,
        platform_instance=dataset.platform_instance,
    ).build()

    # Build aspects conditionally
    properties = build_dataset_properties(
        name=dataset.name,
        description=dataset.description,
        custom_properties=dataset.custom_properties,
    )

    ownership = (
        build_ownership(owner_urns=dataset.owners)
        if dataset.owners
        else None
    )

    tags = (
        build_global_tags(tags=dataset.tags)
        if dataset.tags
        else None
    )

    terms = (
        build_glossary_terms(
            term_urns=[
                t if t.startswith("urn:li:") else f"urn:li:glossaryTerm:{t}"
                for t in dataset.glossary_terms
            ]
        )
        if dataset.glossary_terms
        else None
    )

    schema = (
        build_schema_metadata(
            platform=dataset.platform,
            schema_name=dataset.name,
            fields=dataset.schema_fields,
        )
        if dataset.schema_fields
        else None
    )

    return create_mcps_for_entity(
        entity_urn=urn,
        aspects=[properties, ownership, tags, terms, schema],
    )


def run_emission(config: EmissionConfig, dry_run: bool = False) -> int:
    """Execute the metadata emission workflow.

    Args:
        config: Parsed emission configuration.
        dry_run: If True, build MCPs but don't emit them.

    Returns:
        Total number of MCPs emitted (or that would be emitted in dry-run).
    """
    # Build all MCPs
    all_mcps: List[MetadataChangeProposalWrapper] = []
    for dataset in config.datasets:
        mcps = build_mcps_for_dataset(dataset)
        all_mcps.extend(mcps)
        logger.info(
            "Prepared %d MCPs for dataset %s on %s",
            len(mcps),
            dataset.name,
            dataset.platform,
        )

    if not all_mcps:
        logger.warning("No MCPs to emit. Check your configuration.")
        return 0

    logger.info("Total MCPs to emit: %d", len(all_mcps))

    if dry_run:
        logger.info("DRY RUN - printing MCPs without emitting:")
        for mcp in all_mcps:
            print(json.dumps(mcp.to_obj(simplified_structure=True), indent=2))
        return len(all_mcps)

    # Create emitter and emit
    if config.emitter_type == "kafka":
        emitter = create_kafka_emitter(
            bootstrap_servers=config.kafka.bootstrap_servers,
            schema_registry_url=config.kafka.schema_registry_url,
            topic_routes=config.kafka.topic_routes,
        )
        count = emit_mcps_via_kafka(emitter, all_mcps)
    else:
        emitter = create_rest_emitter(
            gms_server=config.rest.gms_server,
            token=config.rest.token,
            timeout_sec=config.rest.timeout_sec,
            retry_max_times=config.rest.retry_max_times,
            disable_ssl_verification=config.rest.disable_ssl_verification,
        )
        count = emit_mcps_via_rest(emitter, all_mcps)

    logger.info("Emission complete. %d MCPs emitted successfully.", count)
    return count


def main() -> None:
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "-c", "--config",
        required=True,
        help="Path to YAML configuration file.",
    )
    parser.add_argument(
        "--emitter",
        choices=["rest", "kafka"],
        default=None,
        help="Override emitter type from config (rest or kafka).",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Build and print MCPs without emitting to DataHub.",
    )
    parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        help="Enable debug logging.",
    )
    args = parser.parse_args()

    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)

    config = load_config(args.config)

    if args.emitter:
        config.emitter_type = args.emitter

    try:
        count = run_emission(config, dry_run=args.dry_run)
        logger.info("Done. Total MCPs processed: %d", count)
    except Exception:
        logger.exception("Metadata emission failed")
        sys.exit(1)


if __name__ == "__main__":
    main()
