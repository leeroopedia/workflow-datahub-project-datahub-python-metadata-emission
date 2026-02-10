"""Tests for MCP construction helpers."""

from datahub.metadata.schema_classes import DatasetPropertiesClass

from src.metadata.proposals import create_mcp, create_mcps_for_entity


SAMPLE_URN = "urn:li:dataset:(urn:li:dataPlatform:snowflake,my_db.table,PROD)"


def test_create_mcp():
    props = DatasetPropertiesClass(name="test")
    mcp = create_mcp(entity_urn=SAMPLE_URN, aspect=props)
    assert mcp.entityUrn == SAMPLE_URN
    assert mcp.aspectName == "datasetProperties"


def test_create_mcps_for_entity():
    props = DatasetPropertiesClass(name="test")
    mcps = create_mcps_for_entity(
        entity_urn=SAMPLE_URN,
        aspects=[props],
    )
    assert len(mcps) == 1
    assert mcps[0].entityUrn == SAMPLE_URN


def test_create_mcps_skips_none_aspects():
    props = DatasetPropertiesClass(name="test")
    mcps = create_mcps_for_entity(
        entity_urn=SAMPLE_URN,
        aspects=[props, None, None],
    )
    assert len(mcps) == 1
