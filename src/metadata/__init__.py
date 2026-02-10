"""Metadata construction helpers for building URNs, aspects, and MCPs."""

from src.metadata.urns import DatasetUrnBuilder, UserUrnBuilder, TagUrnBuilder
from src.metadata.aspects import (
    build_dataset_properties,
    build_ownership,
    build_global_tags,
    build_glossary_terms,
    build_schema_metadata,
)
from src.metadata.proposals import create_mcp, create_mcps_for_entity

__all__ = [
    "DatasetUrnBuilder",
    "UserUrnBuilder",
    "TagUrnBuilder",
    "build_dataset_properties",
    "build_ownership",
    "build_global_tags",
    "build_glossary_terms",
    "build_schema_metadata",
    "create_mcp",
    "create_mcps_for_entity",
]
