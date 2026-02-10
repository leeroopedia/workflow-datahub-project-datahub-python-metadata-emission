"""Tests for configuration loading."""

import os
import tempfile
from pathlib import Path

import yaml

from src.utils.config import load_config


def test_load_config_minimal():
    config_data = {
        "emitter_type": "rest",
        "rest": {"gms_server": "http://test:8080"},
        "datasets": [
            {
                "platform": "mysql",
                "name": "mydb.users",
                "description": "Users table",
            }
        ],
    }
    with tempfile.NamedTemporaryFile(mode="w", suffix=".yaml", delete=False) as f:
        yaml.dump(config_data, f)
        f.flush()
        config = load_config(f.name)

    assert config.emitter_type == "rest"
    assert config.rest.gms_server == "http://test:8080"
    assert len(config.datasets) == 1
    assert config.datasets[0].platform == "mysql"
    assert config.datasets[0].name == "mydb.users"
    os.unlink(f.name)


def test_load_config_env_override(monkeypatch):
    config_data = {
        "emitter_type": "rest",
        "rest": {"gms_server": "http://yaml-server:8080"},
        "datasets": [],
    }
    monkeypatch.setenv("DATAHUB_GMS_URL", "http://env-server:8080")

    with tempfile.NamedTemporaryFile(mode="w", suffix=".yaml", delete=False) as f:
        yaml.dump(config_data, f)
        f.flush()
        config = load_config(f.name)

    assert config.rest.gms_server == "http://env-server:8080"
    os.unlink(f.name)


def test_load_config_file_not_found():
    import pytest
    with pytest.raises(FileNotFoundError):
        load_config("/nonexistent/config.yaml")
