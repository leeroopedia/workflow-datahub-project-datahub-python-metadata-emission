# DataHub Python Metadata Emission

> Programmatically push metadata to DataHub from Python using REST or Kafka emitters.

## Overview

### What is this?

This project provides a structured workflow for emitting metadata to [DataHub](https://datahubproject.io/) from Python applications. Instead of using CLI recipe files, it uses the DataHub Python SDK as a library to construct and send metadata change proposals (MCPs) directly from code.

### Why use this?

When you need to update DataHub metadata from custom Python code — CI/CD pipelines, orchestration scripts, data quality checks, or any programmatic context — the CLI recipe approach is too rigid. This workflow gives you full control over what metadata is emitted, when, and how, with two transport options:

- **REST**: Synchronous HTTP calls to DataHub GMS. Simple setup, immediate acknowledgment.
- **Kafka**: Asynchronous message production. Decoupled from server availability, higher throughput.

### When to use this?

Use this workflow when you need to:

- Emit metadata from custom Python scripts or applications
- Integrate metadata updates into CI/CD pipelines
- Programmatically register datasets, set ownership, or apply tags
- Push schema metadata from data processing jobs
- Batch-update metadata across many entities from code

**Example use cases:**

- A data pipeline registers its output datasets in DataHub after each run
- A CI job updates dataset ownership when a team config file changes
- A monitoring script tags datasets that fail quality checks
- An onboarding tool creates DataHub entities for new data sources

---

## Quick Start

### Prerequisites

- Python 3.10+
- A running DataHub instance (GMS server at `http://localhost:8080` for local, or your deployment URL)

### Installation

```bash
git clone https://github.com/leeroopedia/workflow-datahub-project-datahub-python-metadata-emission.git
cd workflow-datahub-project-datahub-python-metadata-emission
pip install -r requirements.txt
```

For Kafka emission, also install:

```bash
pip install 'acryl-datahub[datahub-kafka]'
```

### Basic Usage

```bash
# Emit metadata from a YAML config (dry-run to preview without emitting)
python scripts/emit_metadata.py --config config/example.yaml --dry-run

# Emit to a running DataHub instance
python scripts/emit_metadata.py --config config/example.yaml

# Emit a single dataset via CLI flags
python scripts/emit_single.py \
    --platform snowflake \
    --dataset "my_db.my_schema.users" \
    --description "User accounts table" \
    --owners alice bob \
    --tags PII
```

---

## Project Structure

```
workflow-datahub-project-datahub-python-metadata-emission/
├── README.md
├── requirements.txt
├── .gitignore
├── config/
│   ├── example.yaml              # Full configuration example
│   └── minimal.yaml              # Minimal single-dataset config
├── src/
│   ├── __init__.py
│   ├── emitters/                  # Transport layer (REST / Kafka)
│   │   ├── __init__.py
│   │   ├── rest.py                # REST emitter wrapper
│   │   └── kafka.py               # Kafka emitter wrapper
│   ├── metadata/                  # Metadata construction
│   │   ├── __init__.py
│   │   ├── urns.py                # URN builders for entities
│   │   ├── aspects.py             # Aspect factories (ownership, tags, schema)
│   │   └── proposals.py           # MCP creation helpers
│   └── utils/
│       ├── __init__.py
│       └── config.py              # YAML config loading with env overrides
├── scripts/
│   ├── emit_metadata.py           # Main entry point (YAML-driven)
│   └── emit_single.py             # Quick single-dataset emitter (CLI-driven)
├── examples/
│   ├── quick_start.py             # Minimal standalone example
│   ├── emit_with_schema.py        # Dataset with schema fields
│   └── kafka_emission.py          # Kafka transport example
└── tests/
    ├── test_urns.py
    ├── test_aspects.py
    ├── test_proposals.py
    └── test_config.py
```

**Why this structure?** The code is organized by responsibility: `emitters/` handles transport concerns, `metadata/` handles construction of DataHub objects, and `utils/` handles configuration. This separation means you can swap transports (REST vs Kafka) without changing metadata construction logic, and you can reuse the metadata builders in your own applications by importing from `src/metadata/`.

---

## Configuration

### YAML Configuration

The `config/example.yaml` file defines which emitter to use and which datasets to emit metadata for. See the comments in that file for all available options.

### Environment Variable Overrides

Sensitive values can be set via environment variables, which take precedence over YAML:

| Variable | Overrides | Description |
|----------|-----------|-------------|
| `DATAHUB_GMS_URL` | `rest.gms_server` | DataHub GMS server URL |
| `DATAHUB_GMS_TOKEN` | `rest.token` | Personal Access Token |
| `DATAHUB_KAFKA_BOOTSTRAP` | `kafka.bootstrap_servers` | Kafka broker address |
| `DATAHUB_SCHEMA_REGISTRY_URL` | `kafka.schema_registry_url` | Schema Registry URL |

### Key Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `emitter_type` | Transport: `rest` or `kafka` | `rest` |
| `rest.gms_server` | GMS endpoint URL | `http://localhost:8080` |
| `rest.token` | Authentication token | `None` |
| `rest.timeout_sec` | Request timeout in seconds | `30` |
| `rest.retry_max_times` | Max retry attempts | `3` |
| `kafka.bootstrap_servers` | Kafka broker(s) | `localhost:9092` |
| `kafka.schema_registry_url` | Avro schema registry | `http://localhost:8081` |

---

## Detailed Usage

### Step-by-Step Guide

The workflow follows five steps, matching the DataHub Python SDK pattern:

**1. Install the SDK**

```bash
pip install 'acryl-datahub[datahub-rest]'    # For REST emission
pip install 'acryl-datahub[datahub-kafka]'   # For Kafka emission
```

**2. Create an Emitter**

```python
from datahub.emitter.rest_emitter import DataHubRestEmitter

emitter = DataHubRestEmitter(
    gms_server="http://localhost:8080",
    token="your-token",  # Optional if auth is disabled
)
emitter.test_connection()
```

**3. Construct Metadata Objects**

```python
from datahub.emitter.mce_builder import make_dataset_urn
from datahub.metadata.schema_classes import DatasetPropertiesClass

dataset_urn = make_dataset_urn("snowflake", "my_db.my_table", "PROD")
properties = DatasetPropertiesClass(
    name="my_table",
    description="Customer transactions.",
)
```

**4. Wrap in a MetadataChangeProposal**

```python
from datahub.emitter.mcp import MetadataChangeProposalWrapper

mcp = MetadataChangeProposalWrapper(
    entityUrn=dataset_urn,
    aspect=properties,
)
```

**5. Emit**

```python
emitter.emit(mcp)
```

### Advanced Options

**Using Kafka instead of REST:**

```bash
python scripts/emit_metadata.py --config config/example.yaml --emitter kafka
```

**Verbose logging for debugging:**

```bash
python scripts/emit_metadata.py --config config/example.yaml --verbose
```

**Dry-run to inspect MCPs as JSON:**

```bash
python scripts/emit_metadata.py --config config/example.yaml --dry-run
```

---

## Development

### Running Tests

```bash
pip install -r requirements.txt
pytest tests/ -v
```

### Code Style

The project uses type annotations throughout. Code is formatted with standard Python conventions.

---

## References

- [DataHub Documentation](https://datahubproject.io/docs/)
- [Python SDK Guide (as-a-library)](https://datahubproject.io/docs/metadata-ingestion/as-a-library)
- [DataHub GitHub Repository](https://github.com/datahub-project/datahub)
- [MetadataChangeProposal Explained](https://datahubproject.io/docs/advanced/mcp-mcl)
- [DataHub REST Emitter API](https://datahubproject.io/docs/metadata-ingestion/sink_docs/datahub)

---

## License

This project is provided under the [Apache License 2.0](https://www.apache.org/licenses/LICENSE-2.0).
