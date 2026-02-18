"""
System models for ODCS Agent Guide.

These models represent internal system data structures for validation,
templates, search results, and other system components.
"""

from enum import Enum
from typing import Any

from pydantic import BaseModel, Field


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
    expected_type: str | None = Field(None, description="Expected data type")
    current_value: Any | None = Field(None, description="Current invalid value")


class ValidationResult(BaseModel):
    """Result of validation operation."""

    is_valid: bool = Field(..., description="Whether validation passed")
    errors: list[ValidationError] = Field(
        default_factory=list, description="Validation errors"
    )
    warnings: list[str] = Field(default_factory=list, description="Validation warnings")


class Template(BaseModel):
    """ODCS template model."""

    id: str = Field(..., description="Unique template identifier")
    name: str = Field(..., description="Template display name")
    description: str = Field(..., description="Template description")
    category: str = Field(..., description="Template category")
    industry: str | None = Field(None, description="Industry classification")
    use_case: str = Field(..., description="Primary use case")
    template_data: dict[str, Any] = Field(..., description="Template content")
    created_by: str = Field(..., description="Template creator")
    created_at: str = Field(..., description="Creation timestamp")


class SearchResult(BaseModel):
    """RAG search result."""

    content: str = Field(..., description="Retrieved content")
    relevance_score: float = Field(..., description="Relevance score")
    source: str = Field(..., description="Source document")
    section: str | None = Field(None, description="Document section")


class AgentActionType(str, Enum):
    """Type of action the agent should take."""

    GENERATE_CONTRACT = "generate_contract"
    CONVERSATIONAL_RESPONSE = "conversational_response"


class AgentActionDecision(BaseModel):
    """Agent's decision on what action to take."""

    action_type: AgentActionType = Field(
        ..., description="Type of action to take"
    )
    reasoning: str = Field(
        ..., description="Reasoning for the decision"
    )
    requires_context: bool = Field(
        default=False, description="Whether current editor context is needed"
    )


class AgentResponse(BaseModel):
    """Agent response model."""

    message: str = Field(..., description="Agent response message")
    suggestions: list[str] = Field(
        default_factory=list, description="Suggested actions"
    )
    validation_results: ValidationResult | None = Field(
        None, description="Validation results"
    )
    next_steps: list[str] = Field(
        default_factory=list, description="Recommended next steps"
    )
    modified_content: str | None = Field(
        None, description="Modified editor content if tool was used"
    )
    modification_reason: str | None = Field(
        None, description="Reason for content modification"
    )
    source_documents: list[dict] | None = Field(
        None, description="RAG source documents used for response"
    )
