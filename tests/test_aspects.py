"""Tests for aspect construction helpers."""

from src.metadata.aspects import (
    build_dataset_properties,
    build_global_tags,
    build_glossary_terms,
    build_ownership,
    build_schema_metadata,
)


def test_build_dataset_properties():
    props = build_dataset_properties(
        name="my_table",
        description="A test table",
        custom_properties={"team": "analytics"},
    )
    assert props.name == "my_table"
    assert props.description == "A test table"
    assert props.customProperties == {"team": "analytics"}


def test_build_dataset_properties_defaults():
    props = build_dataset_properties()
    assert props.customProperties == {}


def test_build_ownership_with_urns():
    ownership = build_ownership(
        owner_urns=["urn:li:corpuser:alice", "urn:li:corpGroup:team"],
    )
    assert len(ownership.owners) == 2


def test_build_ownership_auto_converts_usernames():
    ownership = build_ownership(owner_urns=["alice", "bob"])
    owner_urns = [o.owner for o in ownership.owners]
    assert "urn:li:corpuser:alice" in owner_urns
    assert "urn:li:corpuser:bob" in owner_urns


def test_build_global_tags():
    tags = build_global_tags(["PII", "Finance"])
    assert len(tags.tags) == 2


def test_build_glossary_terms():
    terms = build_glossary_terms(
        ["urn:li:glossaryTerm:Sensitive", "urn:li:glossaryTerm:PII"]
    )
    assert len(terms.terms) == 2


def test_build_schema_metadata():
    schema = build_schema_metadata(
        platform="mysql",
        schema_name="users",
        fields=[
            {"name": "id", "type": "number", "description": "Primary key"},
            {"name": "email", "type": "string"},
            {"name": "active", "type": "boolean"},
        ],
    )
    assert schema.schemaName == "users"
    assert len(schema.fields) == 3
    assert schema.fields[0].fieldPath == "id"
    assert schema.fields[0].description == "Primary key"


def test_build_schema_metadata_unknown_type_defaults_to_string():
    schema = build_schema_metadata(
        platform="custom",
        schema_name="test",
        fields=[{"name": "col", "type": "unknown_type"}],
    )
    assert len(schema.fields) == 1
