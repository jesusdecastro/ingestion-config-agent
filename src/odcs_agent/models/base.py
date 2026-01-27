"""
Base model classes and common validation patterns for ODCS models.

This module provides the foundation for all ODCS Pydantic models with
consistent configuration and validation patterns.
"""

from typing import Any, Optional
from pydantic import BaseModel, ConfigDict, Field


class ODCSBaseModel(BaseModel):
    """Base class for all ODCS models with common validation patterns.
    
    Provides consistent Pydantic v2 configuration and validation behavior
    across all ODCS model classes.
    """
    
    model_config = ConfigDict(
        extra="forbid",
        validate_assignment=True,
        str_strip_whitespace=True,
        use_enum_values=True,
        validate_default=True,
        frozen=False,
    )


class ValidationError(ODCSBaseModel):
    """Structured validation error information.
    
    Provides detailed error context for validation failures including
    field paths, error types, and suggested fixes.
    """
    
    field_path: str = Field(..., description="Dot-separated path to the field")
    error_type: str = Field(..., description="Type of validation error")
    message: str = Field(..., description="Human-readable error message")
    suggested_fix: Optional[str] = Field(None, description="Suggested correction")
    error_code: Optional[str] = Field(None, description="Machine-readable error code")
    current_value: Optional[Any] = Field(None, description="Current invalid value")


class ValidationResult(ODCSBaseModel):
    """Complete validation result with errors and metadata.
    
    Collects all validation errors and warnings from a validation operation
    with structured reporting capabilities.
    """
    
    is_valid: bool = Field(..., description="Whether validation passed")
    errors: list[ValidationError] = Field(
        default_factory=list, description="Validation errors"
    )
    warnings: list[ValidationError] = Field(
        default_factory=list, description="Validation warnings"
    )
    validation_metadata: dict[str, Any] = Field(
        default_factory=dict, description="Additional validation context"
    )
    
    def add_error(
        self, 
        field_path: str, 
        message: str, 
        error_type: str = "validation",
        suggested_fix: Optional[str] = None,
        error_code: Optional[str] = None,
        current_value: Optional[Any] = None
    ) -> None:
        """Add a validation error to the result.
        
        :param field_path: Dot-separated path to the field
        :param message: Human-readable error message
        :param error_type: Type of validation error
        :param suggested_fix: Optional suggested correction
        :param error_code: Optional machine-readable error code
        :param current_value: Optional current invalid value
        """
        error = ValidationError(
            field_path=field_path,
            error_type=error_type,
            message=message,
            suggested_fix=suggested_fix,
            error_code=error_code,
            current_value=current_value
        )
        self.errors.append(error)
        self.is_valid = False
    
    def add_warning(
        self, 
        field_path: str, 
        message: str,
        suggested_fix: Optional[str] = None
    ) -> None:
        """Add a validation warning to the result.
        
        :param field_path: Dot-separated path to the field
        :param message: Human-readable warning message
        :param suggested_fix: Optional suggested correction
        """
        warning = ValidationError(
            field_path=field_path,
            error_type="warning",
            message=message,
            suggested_fix=suggested_fix
        )
        self.warnings.append(warning)
    
    def has_errors(self) -> bool:
        """Check if validation result has any errors."""
        return len(self.errors) > 0
    
    def has_warnings(self) -> bool:
        """Check if validation result has any warnings."""
        return len(self.warnings) > 0
    
    def get_error_summary(self) -> str:
        """Get a summary of all validation errors."""
        if not self.has_errors():
            return "No validation errors"
        
        error_count = len(self.errors)
        warning_count = len(self.warnings)
        
        summary = f"{error_count} error{'s' if error_count != 1 else ''}"
        if warning_count > 0:
            summary += f", {warning_count} warning{'s' if warning_count != 1 else ''}"
        
        return summary