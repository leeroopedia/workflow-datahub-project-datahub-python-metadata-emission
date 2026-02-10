"""URN builder helpers for constructing DataHub entity identifiers.

DataHub uses Uniform Resource Names (URNs) to uniquely identify entities.
This module provides builder classes that wrap the mce_builder functions
with validation and a fluent interface.
"""

import logging
from dataclasses import dataclass
from typing import Optional

from datahub.emitter.mce_builder import (
    DEFAULT_ENV,
    make_data_flow_urn,
    make_data_job_urn,
    make_dataset_urn,
    make_dataset_urn_with_platform_instance,
    make_domain_urn,
    make_group_urn,
    make_tag_urn,
    make_term_urn,
    make_user_urn,
)

logger = logging.getLogger(__name__)


@dataclass
class DatasetUrnBuilder:
    """Builder for dataset URN strings.

    Examples:
        >>> builder = DatasetUrnBuilder(platform="snowflake", name="my_db.my_table")
        >>> builder.build()
        'urn:li:dataset:(urn:li:dataPlatform:snowflake,my_db.my_table,PROD)'

        >>> builder = DatasetUrnBuilder(
        ...     platform="bigquery",
        ...     name="project.dataset.table",
        ...     env="DEV",
        ...     platform_instance="us-east1",
        ... )
        >>> builder.build()
        'urn:li:dataset:(...)'
    """

    platform: str
    name: str
    env: str = DEFAULT_ENV
    platform_instance: Optional[str] = None

    def build(self) -> str:
        """Build the dataset URN string."""
        if not self.platform:
            raise ValueError("platform is required for dataset URN")
        if not self.name:
            raise ValueError("name is required for dataset URN")

        if self.platform_instance:
            urn = make_dataset_urn_with_platform_instance(
                platform=self.platform,
                name=self.name,
                platform_instance=self.platform_instance,
                env=self.env,
            )
        else:
            urn = make_dataset_urn(
                platform=self.platform,
                name=self.name,
                env=self.env,
            )
        logger.debug("Built dataset URN: %s", urn)
        return urn


@dataclass
class UserUrnBuilder:
    """Builder for corpuser URN strings.

    Examples:
        >>> UserUrnBuilder(username="alice").build()
        'urn:li:corpuser:alice'
    """

    username: str

    def build(self) -> str:
        """Build the user URN string."""
        if not self.username:
            raise ValueError("username is required for user URN")
        return make_user_urn(self.username)


@dataclass
class TagUrnBuilder:
    """Builder for tag URN strings.

    Examples:
        >>> TagUrnBuilder(tag="PII").build()
        'urn:li:tag:PII'
    """

    tag: str

    def build(self) -> str:
        """Build the tag URN string."""
        if not self.tag:
            raise ValueError("tag is required for tag URN")
        return make_tag_urn(self.tag)


def build_group_urn(groupname: str) -> str:
    """Build a corp group URN.

    Args:
        groupname: The group name (e.g., "data-engineering").

    Returns:
        URN string like "urn:li:corpGroup:data-engineering".
    """
    return make_group_urn(groupname)


def build_domain_urn(domain: str) -> str:
    """Build a domain URN.

    Args:
        domain: The domain identifier.

    Returns:
        URN string like "urn:li:domain:engineering".
    """
    return make_domain_urn(domain)


def build_glossary_term_urn(term: str) -> str:
    """Build a glossary term URN.

    Args:
        term: The glossary term identifier.

    Returns:
        URN string like "urn:li:glossaryTerm:sensitive_data".
    """
    return make_term_urn(term)


def build_data_flow_urn(
    orchestrator: str,
    flow_id: str,
    cluster: str = "prod",
    platform_instance: Optional[str] = None,
) -> str:
    """Build a data flow (pipeline) URN.

    Args:
        orchestrator: Platform name (e.g., "airflow", "prefect").
        flow_id: Flow/DAG identifier.
        cluster: Cluster name, defaults to "prod".
        platform_instance: Optional platform instance.

    Returns:
        URN string like "urn:li:dataFlow:(urn:li:dataPlatform:airflow,my_dag,prod)".
    """
    return make_data_flow_urn(
        orchestrator=orchestrator,
        flow_id=flow_id,
        cluster=cluster,
        platform_instance=platform_instance,
    )


def build_data_job_urn(
    orchestrator: str,
    flow_id: str,
    job_id: str,
    cluster: str = "prod",
    platform_instance: Optional[str] = None,
) -> str:
    """Build a data job (task) URN.

    Args:
        orchestrator: Platform name (e.g., "airflow").
        flow_id: Parent flow/DAG identifier.
        job_id: Job/task identifier.
        cluster: Cluster name, defaults to "prod".
        platform_instance: Optional platform instance.

    Returns:
        URN string like "urn:li:dataJob:(urn:li:dataFlow:(...),my_task)".
    """
    return make_data_job_urn(
        orchestrator=orchestrator,
        flow_id=flow_id,
        job_id=job_id,
        cluster=cluster,
        platform_instance=platform_instance,
    )
