"""
System models for ODCS Agent Guide.

These models represent internal system data structures for validation,
templates, search results, and other system components.
"""

from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from enum import Enum


class ExperienceLevel(str, Enum):
    """User experience levels for progressive interface."""

    BEGINNER = "beginner"
    INTERMEDIATE = "intermediate"
    ADVANCED = "advanced"


class ODCSSection(str, Enum):
    """ODCS DataContract sections."""

    METADATA = "metadata"
    SCHEDULING = "scheduling"
    TECHNICAL_INGESTION = "technical_ingestion"
    FUNCTIONAL_INGESTION = "functional_ingestion"
    ANONYMIZATION = "anonymization"


class ValidationError(BaseModel):
    """Validation error details."""

    field: str = Field(..., description="Field name that failed validation")
    message: str = Field(..., description="Error message")
    expected_type: Optional[str] = Field(None, description="Expected data type")
    current_value: Optional[Any] = Field(None, description="Current invalid value")


class ValidationResult(BaseModel):
    """Result of validation operation."""

    is_valid: bool = Field(..., description="Whether validation passed")
    errors: List[ValidationError] = Field(
        default_factory=list, description="Validation errors"
    )
    warnings: List[str] = Field(default_factory=list, description="Validation warnings")


class Template(BaseModel):
    """ODCS template model."""

    id: str = Field(..., description="Unique template identifier")
    name: str = Field(..., description="Template display name")
    description: str = Field(..., description="Template description")
    category: str = Field(..., description="Template category")
    industry: Optional[str] = Field(None, description="Industry classification")
    use_case: str = Field(..., description="Primary use case")
    template_data: Dict[str, Any] = Field(..., description="Template content")
    created_by: str = Field(..., description="Template creator")
    created_at: str = Field(..., description="Creation timestamp")


class SearchResult(BaseModel):
    """RAG search result."""

    content: str = Field(..., description="Retrieved content")
    relevance_score: float = Field(..., description="Relevance score")
    source: str = Field(..., description="Source document")
    section: Optional[str] = Field(None, description="Document section")


class AgentResponse(BaseModel):
    """Agent response model."""

    message: str = Field(..., description="Agent response message")
    suggestions: List[str] = Field(
        default_factory=list, description="Suggested actions"
    )
    validation_results: Optional[ValidationResult] = Field(
        None, description="Validation results"
    )
    next_steps: List[str] = Field(
        default_factory=list, description="Recommended next steps"
    )
    modified_content: Optional[str] = Field(
        None, description="Modified editor content if tool was used"
    )
    modification_reason: Optional[str] = Field(
        None, description="Reason for content modification"
    )
