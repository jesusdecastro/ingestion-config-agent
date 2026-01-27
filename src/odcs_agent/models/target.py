"""
Target system destination models for ODCS DataContracts.

This module provides models for configuring various target systems
including cloud storage and data platforms.
"""

from enum import Enum
from typing import Any, Dict, Optional

from pydantic import Field, field_validator

from .base import ODCSBaseModel


class TargetType(str, Enum):
    """Supported target system types."""
    
    AWS_S3 = "aws_s3"
    AZURE_DATA_LAKE = "azure_data_lake"
    GCP_CLOUD_STORAGE = "gcp_cloud_storage"
    DATABRICKS = "databricks"


class StorageLayer(str, Enum):
    """Data storage layers."""
    
    RAW = "raw"
    SILVER = "silver"
    GOLD = "gold"


class TargetConfiguration(ODCSBaseModel):
    """Target system destination and storage configuration.
    
    Defines where and how to store processed data.
    """
    
    type: TargetType = Field(..., description="Type of target system")
    storage_layer: StorageLayer = Field(
        ..., description="Data storage layer (raw, silver, gold)"
    )
    path_pattern: str = Field(
        ..., description="Path pattern for data storage"
    )
    partition_columns: list[str] = Field(
        default_factory=list, description="Columns used for partitioning"
    )
    file_format: str = Field(
        default="parquet", description="File format for data storage"
    )
    additional_config: Optional[Dict[str, Any]] = Field(
        default_factory=dict, description="Additional target-specific configuration"
    )
    
    @field_validator('path_pattern')
    @classmethod
    def validate_path_pattern(cls, v):
        """Validate path pattern follows naming conventions.
        
        :param v: Path pattern string
        :returns: Validated path pattern
        :raises ValueError: If path pattern is invalid
        """
        if not v or not v.strip():
            raise ValueError("Path pattern cannot be empty")
        
        # Basic validation - should not start with /
        if v.startswith('/'):
            raise ValueError("Path pattern should not start with '/'")
        
        return v.strip()
    
    @field_validator('file_format')
    @classmethod
    def validate_file_format(cls, v):
        """Validate file format is supported.
        
        :param v: File format string
        :returns: Validated file format
        :raises ValueError: If file format is not supported
        """
        supported_formats = ['parquet', 'json', 'csv', 'avro', 'delta']
        if v.lower() not in supported_formats:
            raise ValueError(
                f"Unsupported file format: {v}. "
                f"Supported formats: {', '.join(supported_formats)}"
            )
        return v.lower()
    
    def get_storage_path(self, table_name: str) -> str:
        """Generate storage path for a specific table.
        
        :param table_name: Name of the table
        :returns: Full storage path
        """
        return f"{self.path_pattern}/{self.storage_layer.value}/{table_name}"
    
    def get_target_summary(self) -> str:
        """Get a summary of the target configuration."""
        return (
            f"{self.type.value} target in {self.storage_layer.value} layer "
            f"({self.file_format} format)"
        )