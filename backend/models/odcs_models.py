"""
ODCS (Open Data Contract Standard) data models.

These models represent the core ODCS DataContract structure according to the specification.
"""

from enum import Enum
from typing import Any

from pydantic import Field, field_validator

from .base import ODCSBaseModel


class IngestionType(str, Enum):
    """Valid ingestion types for functional ingestion."""

    SNAPSHOT = "snapshot"
    ACCUMULATION = "accumulation"
    CONSOLIDATION = "consolidation"
    SCD2 = "scd2"


class IngestionMode(str, Enum):
    """Valid ingestion modes for functional ingestion."""

    FULL = "full"
    INCREMENTAL = "incremental"


class Ingestion(ODCSBaseModel):
    """Main ingestion configuration model.

    Defines the ingestion type, mode, and additional parameters
    for data processing operations.
    """

    type: IngestionType = Field(..., description="Type of ingestion to perform")
    mode: IngestionMode = Field(..., description="Mode of data extraction")
    accept_empty: bool = Field(
        default=False, description="Whether to accept empty result sets"
    )

    @field_validator("type", "mode")
    @classmethod
    def validate_ingestion_combination(cls, v, info):
        """Validate that ingestion type and mode combinations are valid.

        :param v: The field value being validated
        :param info: Validation context information
        :returns: The validated value
        :raises ValueError: If combination is invalid
        """
        # All current combinations are valid, but this provides
        # a place for future business rule validation
        return v


class ContractMetadata(ODCSBaseModel):
    """Contract metadata section of ODCS DataContract."""

    api_version: str = Field(..., description="Contract standard version")
    kind: str = Field(..., description="Contract type (e.g., DataContract)")
    id: str = Field(..., description="Unique contract identifier")
    version: str = Field(..., description="Contract version")
    status: str = Field(..., description="Contract status (active, deprecated)")
    description: str | None = Field(None, description="Purpose and use of the contract")
    tags: list[str] | None = Field(None, description="Classification tags")
    owner: str = Field(..., description="Team responsible for the contract")
    contact: str = Field(..., description="Contact email for support")


class SchedulingConfig(ODCSBaseModel):
    """Scheduling configuration section of ODCS DataContract."""

    scheduler: str = Field(..., description="Orchestration tool used")
    schedule: dict[str, Any] = Field(..., description="Frequency and dependencies")
    timeout: int | None = Field(None, description="Maximum execution time")
    dependencies: dict[str, Any] | None = Field(
        None, description="IN and OUT conditions"
    )
    execution_window: dict[str, Any] | None = Field(
        None, description="Allowed execution time window"
    )


class TechnicalIngestion(ODCSBaseModel):
    """Technical ingestion section of ODCS DataContract."""

    environment: dict[str, Any] = Field(..., description="Environment configuration")
    source: dict[str, Any] = Field(..., description="Source connection parameters")
    target: dict[str, Any] = Field(..., description="Target parameters")


class FunctionalIngestion(ODCSBaseModel):
    """Functional ingestion section of ODCS DataContract."""

    environment: dict[str, Any] = Field(..., description="Environment configuration")
    ingestion: dict[str, Any] = Field(..., description="Process parameters")
    source: dict[str, Any] = Field(..., description="Source file information")
    target: dict[str, Any] = Field(..., description="Output table details")
    anonymization: dict[str, Any] | None = Field(
        None, description="Anonymization configuration"
    )


class DataContract(ODCSBaseModel):
    """Complete ODCS DataContract model."""

    metadata: ContractMetadata
    scheduling: SchedulingConfig
    technical_ingestion: TechnicalIngestion
    functional_ingestion: FunctionalIngestion
