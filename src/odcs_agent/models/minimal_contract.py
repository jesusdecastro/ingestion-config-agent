"""
Minimal ODCS DataContract model for POC demonstration.

This module provides a simplified DataContract model focusing on
essential sections for proof of concept validation.
"""

from typing import Any, Dict, Optional

from pydantic import Field, field_validator

from .base import ODCSBaseModel
from .odcs_models import IngestionType, IngestionMode


class MinimalContractMetadata(ODCSBaseModel):
    """Minimal contract metadata for POC."""
    
    id: str = Field(..., description="Unique contract identifier")
    version: str = Field(..., description="Contract version")
    owner: str = Field(..., description="Team responsible for the contract")
    description: Optional[str] = Field(
        None, description="Purpose and use of the contract"
    )
    
    @field_validator('id')
    @classmethod
    def validate_id_not_empty(cls, v):
        """Validate ID is not empty."""
        if not v or not v.strip():
            raise ValueError("Contract ID cannot be empty")
        return v.strip()
    
    @field_validator('owner')
    @classmethod
    def validate_owner_not_empty(cls, v):
        """Validate owner is not empty."""
        if not v or not v.strip():
            raise ValueError("Contract owner cannot be empty")
        return v.strip()


class MinimalIngestionConfig(ODCSBaseModel):
    """Minimal ingestion configuration for POC."""
    
    type: IngestionType = Field(..., description="Type of ingestion to perform")
    mode: IngestionMode = Field(..., description="Mode of data extraction")
    accept_empty: bool = Field(
        default=False, 
        description="Whether to accept empty result sets"
    )
    source_table: Optional[str] = Field(
        None, description="Source table name"
    )
    target_table: Optional[str] = Field(
        None, description="Target table name"
    )
    
    @field_validator('type', 'mode')
    @classmethod
    def validate_ingestion_params(cls, v):
        """Validate ingestion parameters are valid enum values."""
        # Pydantic handles enum validation automatically
        return v


class MinimalDataContract(ODCSBaseModel):
    """Minimal ODCS DataContract for POC demonstration.
    
    Focuses on essential metadata and ingestion configuration
    to demonstrate core validation functionality.
    """
    
    metadata: MinimalContractMetadata = Field(
        ..., description="Contract metadata information"
    )
    ingestion: MinimalIngestionConfig = Field(
        ..., description="Ingestion configuration"
    )
    additional_config: Optional[Dict[str, Any]] = Field(
        default_factory=dict, 
        description="Additional configuration parameters"
    )
    
    def get_contract_summary(self) -> str:
        """Get a summary of the contract configuration."""
        return (
            f"Contract {self.metadata.id} v{self.metadata.version} "
            f"({self.ingestion.type.value}/{self.ingestion.mode.value})"
        )
    
    def validate_business_rules(self) -> list[str]:
        """Validate business rules and return any violations.
        
        :returns: List of business rule violations
        """
        violations = []
        
        # Example business rule: SCD2 should use incremental mode
        if (self.ingestion.type == IngestionType.SCD2 and 
            self.ingestion.mode == IngestionMode.FULL):
            violations.append(
                "SCD2 ingestion type typically uses incremental mode"
            )
        
        # Example business rule: Snapshot with incremental might be unusual
        if (self.ingestion.type == IngestionType.SNAPSHOT and 
            self.ingestion.mode == IngestionMode.INCREMENTAL):
            violations.append(
                "Snapshot ingestion with incremental mode is unusual"
            )
        
        return violations