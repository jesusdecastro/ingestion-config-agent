"""
Source system configuration models for ODCS DataContracts.

This module provides models for configuring various source systems
including databases, APIs, and file systems.
"""

from enum import Enum
from typing import Any, Dict, Optional

from pydantic import Field, field_validator

from .base import ODCSBaseModel


class SourceType(str, Enum):
    """Supported source system types."""
    
    SQL_SERVER = "sql_server"
    MYSQL = "mysql"
    POSTGRESQL = "postgresql"
    API = "api"
    FILE = "file"
    KAFKA = "kafka"


class SourceConfiguration(ODCSBaseModel):
    """Source system connection and configuration.
    
    Defines how to connect to and extract data from source systems.
    """
    
    type: SourceType = Field(..., description="Type of source system")
    connection_params: Dict[str, Any] = Field(
        ..., description="Connection parameters specific to source type"
    )
    extraction_query: Optional[str] = Field(
        None, description="SQL query or extraction specification"
    )
    incremental_column: Optional[str] = Field(
        None, description="Column used for incremental extraction"
    )
    
    @field_validator('connection_params')
    @classmethod
    def validate_connection_params(cls, v, info):
        """Validate connection parameters based on source type.
        
        :param v: Connection parameters dictionary
        :param info: Validation context
        :returns: Validated connection parameters
        :raises ValueError: If required parameters are missing
        """
        if not isinstance(v, dict):
            raise ValueError("Connection parameters must be a dictionary")
        
        if not v:
            raise ValueError("Connection parameters cannot be empty")
        
        # Get source type from context if available
        source_type = info.data.get('type') if info.data else None
        
        if source_type == SourceType.SQL_SERVER:
            required_fields = ['server', 'database']
            for field in required_fields:
                if field not in v:
                    raise ValueError(
                        f"SQL Server source missing required field: {field}"
                    )
        
        return v
    
    def get_connection_summary(self) -> str:
        """Get a summary of the connection configuration."""
        return f"{self.type.value} source with {len(self.connection_params)} parameters"