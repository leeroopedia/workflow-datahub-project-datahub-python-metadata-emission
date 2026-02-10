#!/usr/bin/env python3
"""Quick start example: emit metadata for a single dataset using the REST emitter.

This is the simplest possible example of the DataHub Python metadata emission
workflow. It creates a dataset with a description and owner, then emits the
metadata to DataHub via REST.

Prerequisites:
    pip install 'acryl-datahub[datahub-rest]'
    # DataHub GMS running at http://localhost:8080
"""

from datahub.emitter.mce_builder import make_dataset_urn, make_user_urn
from datahub.emitter.mcp import MetadataChangeProposalWrapper
from datahub.emitter.rest_emitter import DataHubRestEmitter
from datahub.metadata.schema_classes import (
    DatasetPropertiesClass,
    OwnerClass,
    OwnershipClass,
    OwnershipTypeClass,
)


def main() -> None:
    # Step 1: Create emitter
    emitter = DataHubRestEmitter(
        gms_server="http://localhost:8080",
        # token="your-token-here",  # Uncomment if auth is enabled
    )

    # Step 2: Build URN
    dataset_urn = make_dataset_urn(
        platform="snowflake",
        name="my_database.my_schema.my_table",
        env="PROD",
    )
    print(f"Dataset URN: {dataset_urn}")

    # Step 3: Build aspects
    properties = DatasetPropertiesClass(
        name="my_table",
        description="An example dataset with customer information.",
        customProperties={
            "team": "analytics",
            "refresh": "daily",
        },
    )

    ownership = OwnershipClass(
        owners=[
            OwnerClass(
                owner=make_user_urn("alice"),
                type=OwnershipTypeClass.DATAOWNER,
            ),
        ]
    )

    # Step 4: Create MCPs
    mcps = [
        MetadataChangeProposalWrapper(entityUrn=dataset_urn, aspect=properties),
        MetadataChangeProposalWrapper(entityUrn=dataset_urn, aspect=ownership),
    ]

    # Step 5: Emit
    for mcp in mcps:
        emitter.emit(mcp)
        print(f"Emitted: {mcp.aspectName}")

    print("Done! Check DataHub UI for the new dataset.")


if __name__ == "__main__":
    main()
