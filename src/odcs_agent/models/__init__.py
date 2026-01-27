"""
Data models for ODCS Agent Guide.

This module contains Pydantic models for ODCS DataContract validation,
system models for validation results, templates, and other core data structures.
"""

from .base import ODCSBaseModel, ValidationError, ValidationResult
from .odcs_models import (
    ContractMetadata,
    SchedulingConfig,
    TechnicalIngestion,
    FunctionalIngestion,
    DataContract,
    IngestionType,
    IngestionMode,
    Ingestion,
)
from .minimal_contract import (
    MinimalContractMetadata,
    MinimalIngestionConfig,
    MinimalDataContract,
)
from .source import SourceType, SourceConfiguration
from .target import TargetType, StorageLayer, TargetConfiguration
from .system_models import (
    Template,
    SearchResult,
    AgentResponse,
    ExperienceLevel,
    ODCSSection,
)
from .validators import (
    ODCSValidator,
    ContractMetadataValidator,
    SchedulingValidator,
    TechnicalIngestionValidator,
    FunctionalIngestionValidator,
    DataContractValidator,
)
from .import_export import (
    parse_and_validate,
    export_contract,
    validate_contract_file,
    create_sample_minimal_contract,
    create_sample_full_contract,
)

__all__ = [
    # Base Models
    "ODCSBaseModel",
    "ValidationError",
    "ValidationResult",
    # ODCS Models
    "ContractMetadata",
    "SchedulingConfig",
    "TechnicalIngestion",
    "FunctionalIngestion",
    "DataContract",
    "IngestionType",
    "IngestionMode",
    "Ingestion",
    # Minimal Contract Models
    "MinimalContractMetadata",
    "MinimalIngestionConfig",
    "MinimalDataContract",
    # Source and Target Models
    "SourceType",
    "SourceConfiguration",
    "TargetType",
    "StorageLayer",
    "TargetConfiguration",
    # System Models
    "Template",
    "SearchResult",
    "AgentResponse",
    "ExperienceLevel",
    "ODCSSection",
    # Validators
    "ODCSValidator",
    "ContractMetadataValidator",
    "SchedulingValidator",
    "TechnicalIngestionValidator",
    "FunctionalIngestionValidator",
    "DataContractValidator",
    # Import/Export Functions
    "parse_and_validate",
    "export_contract",
    "validate_contract_file",
    "create_sample_minimal_contract",
    "create_sample_full_contract",
]
