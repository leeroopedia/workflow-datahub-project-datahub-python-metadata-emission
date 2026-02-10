#!/usr/bin/env python3
"""Emit metadata for a single dataset via CLI arguments.

A lightweight alternative to the YAML-based emit_metadata.py for quick,
one-off metadata emissions from the command line or CI/CD scripts.

Usage:
    python scripts/emit_single.py \\
        --platform snowflake \\
        --dataset "my_db.my_schema.users" \\
        --description "User accounts table" \\
        --owners alice bob \\
        --tags PII Finance

    python scripts/emit_single.py \\
        --platform bigquery \\
        --dataset "project.dataset.table" \\
        --server https://datahub.example.com:8080 \\
        --token "your-token-here"
"""

import argparse
import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.emitters.rest import create_rest_emitter, emit_mcps_via_rest
from src.metadata.urns import DatasetUrnBuilder
from src.metadata.aspects import (
    build_dataset_properties,
    build_global_tags,
    build_ownership,
)
from src.metadata.proposals import create_mcps_for_entity

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger(__name__)


def main() -> None:
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "--platform",
        required=True,
        help="Data platform (e.g., snowflake, bigquery, mysql, postgres).",
    )
    parser.add_argument(
        "--dataset",
        required=True,
        help="Dataset name (e.g., my_db.my_schema.my_table).",
    )
    parser.add_argument(
        "--env",
        default="PROD",
        help="Environment (PROD, DEV, STAGING). Default: PROD.",
    )
    parser.add_argument(
        "--description",
        default=None,
        help="Dataset description.",
    )
    parser.add_argument(
        "--owners",
        nargs="*",
        default=[],
        help="Owner usernames (space-separated).",
    )
    parser.add_argument(
        "--tags",
        nargs="*",
        default=[],
        help="Tag names (space-separated).",
    )
    parser.add_argument(
        "--server",
        default="http://localhost:8080",
        help="DataHub GMS server URL. Default: http://localhost:8080.",
    )
    parser.add_argument(
        "--token",
        default=None,
        help="DataHub authentication token.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Print the dataset URN and aspects without emitting.",
    )
    args = parser.parse_args()

    # Build URN
    urn = DatasetUrnBuilder(
        platform=args.platform,
        name=args.dataset,
        env=args.env,
    ).build()
    logger.info("Dataset URN: %s", urn)

    # Build aspects
    properties = build_dataset_properties(
        name=args.dataset,
        description=args.description,
    )
    ownership = build_ownership(args.owners) if args.owners else None
    tags = build_global_tags(args.tags) if args.tags else None

    mcps = create_mcps_for_entity(
        entity_urn=urn,
        aspects=[properties, ownership, tags],
    )
    logger.info("Built %d MCPs", len(mcps))

    if args.dry_run:
        for mcp in mcps:
            logger.info(
                "  MCP: entity=%s aspect=%s",
                mcp.entityUrn,
                mcp.aspectName,
            )
        logger.info("DRY RUN complete - no metadata emitted.")
        return

    emitter = create_rest_emitter(
        gms_server=args.server,
        token=args.token,
    )
    emit_mcps_via_rest(emitter, mcps)
    logger.info("Metadata emission complete.")


if __name__ == "__main__":
    main()
