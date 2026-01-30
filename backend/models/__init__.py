"""
Data models for ODCS Agent Guide.

This module contains Pydantic models for ODCS DataContract validation,
system models for validation results, templates, and other core data structures.
"""

from .base import ODCSBaseModel, ValidationError, ValidationResult
from .import_export import (
    create_sample_full_contract,
    create_sample_minimal_contract,
    export_contract,
    parse_and_validate,
    validate_contract_file,
)
from .minimal_contract import (
    MinimalContractMetadata,
    MinimalDataContract,
    MinimalIngestionConfig,
)
from .odcs_models import (
    ContractMetadata,
    DataContract,
    FunctionalIngestion,
    Ingestion,
    IngestionMode,
    IngestionType,
    SchedulingConfig,
    TechnicalIngestion,
)
from .source import SourceConfiguration, SourceType
from .system_models import (
    AgentResponse,
    ExperienceLevel,
    ODCSSection,
    SearchResult,
    Template,
)
from .target import StorageLayer, TargetConfiguration, TargetType
from .validators import (
    ContractMetadataValidator,
    DataContractValidator,
    FunctionalIngestionValidator,
    ODCSValidator,
    SchedulingValidator,
    TechnicalIngestionValidator,
)

__all__ = [
    "AgentResponse",
    # ODCS Models
    "ContractMetadata",
    "ContractMetadataValidator",
    "DataContract",
    "DataContractValidator",
    "ExperienceLevel",
    "FunctionalIngestion",
    "FunctionalIngestionValidator",
    "Ingestion",
    "IngestionMode",
    "IngestionType",
    # Minimal Contract Models
    "MinimalContractMetadata",
    "MinimalDataContract",
    "MinimalIngestionConfig",
    # Base Models
    "ODCSBaseModel",
    "ODCSSection",
    # Validators
    "ODCSValidator",
    "SchedulingConfig",
    "SchedulingValidator",
    "SearchResult",
    "SourceConfiguration",
    # Source and Target Models
    "SourceType",
    "StorageLayer",
    "TargetConfiguration",
    "TargetType",
    "TechnicalIngestion",
    "TechnicalIngestionValidator",
    # System Models
    "Template",
    "ValidationError",
    "ValidationResult",
    "create_sample_full_contract",
    "create_sample_minimal_contract",
    "export_contract",
    # Import/Export Functions
    "parse_and_validate",
    "validate_contract_file",
]
