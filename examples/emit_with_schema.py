#!/usr/bin/env python3
"""Example: emit dataset metadata including schema information.

Demonstrates how to emit a dataset with schema metadata (field names,
types, and descriptions), tags, ownership, and custom properties.

Prerequisites:
    pip install 'acryl-datahub[datahub-rest]'
"""

from datahub.emitter.mce_builder import make_dataset_urn, make_user_urn
from datahub.emitter.mcp import MetadataChangeProposalWrapper
from datahub.emitter.rest_emitter import DataHubRestEmitter
from datahub.metadata.schema_classes import (
    DatasetPropertiesClass,
    GlobalTagsClass,
    NumberTypeClass,
    OtherSchemaClass,
    OwnerClass,
    OwnershipClass,
    OwnershipTypeClass,
    SchemaFieldClass,
    SchemaFieldDataTypeClass,
    SchemaMetadataClass,
    StringTypeClass,
    TagAssociationClass,
)


def main() -> None:
    # Create the emitter
    emitter = DataHubRestEmitter(gms_server="http://localhost:8080")

    dataset_urn = make_dataset_urn("postgres", "app_db.public.customers", "PROD")

    # Dataset properties
    properties = DatasetPropertiesClass(
        name="customers",
        description="Customer master data table with profile and subscription info.",
        customProperties={
            "source_system": "PostgreSQL 15",
            "data_owner": "customer-team",
            "sla": "99.9%",
        },
    )

    # Schema metadata with field definitions
    schema = SchemaMetadataClass(
        schemaName="customers",
        platform="urn:li:dataPlatform:postgres",
        version=0,
        hash="",
        platformSchema=OtherSchemaClass(rawSchema=""),
        fields=[
            SchemaFieldClass(
                fieldPath="customer_id",
                type=SchemaFieldDataTypeClass(type=NumberTypeClass()),
                nativeDataType="bigint",
                description="Unique customer identifier (primary key).",
            ),
            SchemaFieldClass(
                fieldPath="email",
                type=SchemaFieldDataTypeClass(type=StringTypeClass()),
                nativeDataType="varchar(255)",
                description="Customer email address.",
            ),
            SchemaFieldClass(
                fieldPath="full_name",
                type=SchemaFieldDataTypeClass(type=StringTypeClass()),
                nativeDataType="varchar(500)",
                description="Customer full name.",
            ),
            SchemaFieldClass(
                fieldPath="subscription_tier",
                type=SchemaFieldDataTypeClass(type=StringTypeClass()),
                nativeDataType="varchar(50)",
                description="Subscription level: free, pro, or enterprise.",
            ),
            SchemaFieldClass(
                fieldPath="created_at",
                type=SchemaFieldDataTypeClass(type=NumberTypeClass()),
                nativeDataType="timestamp",
                description="Account creation timestamp.",
            ),
        ],
    )

    # Ownership
    ownership = OwnershipClass(
        owners=[
            OwnerClass(
                owner=make_user_urn("alice"),
                type=OwnershipTypeClass.DATAOWNER,
            ),
            OwnerClass(
                owner=make_user_urn("bob"),
                type=OwnershipTypeClass.PRODUCER,
            ),
        ]
    )

    # Tags
    tags = GlobalTagsClass(
        tags=[
            TagAssociationClass(tag="urn:li:tag:PII"),
            TagAssociationClass(tag="urn:li:tag:CustomerData"),
        ]
    )

    # Emit all aspects
    for aspect in [properties, schema, ownership, tags]:
        mcp = MetadataChangeProposalWrapper(
            entityUrn=dataset_urn,
            aspect=aspect,
        )
        emitter.emit(mcp)
        print(f"Emitted: {mcp.aspectName}")

    print(f"\nDataset '{dataset_urn}' metadata emitted successfully.")
    print("View it at: http://localhost:9002")


if __name__ == "__main__":
    main()
