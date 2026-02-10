"""Tests for URN builder helpers."""

import pytest

from src.metadata.urns import DatasetUrnBuilder, TagUrnBuilder, UserUrnBuilder


def test_dataset_urn_default_env():
    urn = DatasetUrnBuilder(platform="snowflake", name="db.table").build()
    assert "urn:li:dataset:" in urn
    assert "snowflake" in urn
    assert "db.table" in urn
    assert "PROD" in urn


def test_dataset_urn_custom_env():
    urn = DatasetUrnBuilder(platform="mysql", name="mydb.users", env="DEV").build()
    assert "DEV" in urn


def test_dataset_urn_with_platform_instance():
    urn = DatasetUrnBuilder(
        platform="bigquery",
        name="project.dataset.table",
        platform_instance="us-east1",
    ).build()
    assert "bigquery" in urn


def test_dataset_urn_empty_platform_raises():
    with pytest.raises(ValueError, match="platform"):
        DatasetUrnBuilder(platform="", name="table").build()


def test_dataset_urn_empty_name_raises():
    with pytest.raises(ValueError, match="name"):
        DatasetUrnBuilder(platform="snowflake", name="").build()


def test_user_urn():
    urn = UserUrnBuilder(username="alice").build()
    assert urn == "urn:li:corpuser:alice"


def test_user_urn_empty_raises():
    with pytest.raises(ValueError, match="username"):
        UserUrnBuilder(username="").build()


def test_tag_urn():
    urn = TagUrnBuilder(tag="PII").build()
    assert urn == "urn:li:tag:PII"


def test_tag_urn_empty_raises():
    with pytest.raises(ValueError, match="tag"):
        TagUrnBuilder(tag="").build()
