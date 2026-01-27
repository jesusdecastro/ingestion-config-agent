"""
Template management models for ODCS Agent.

Enhanced template models with hierarchical categorization, usage tracking,
and validation capabilities for the Template Knowledge System.
"""

from datetime import datetime
from enum import Enum
from typing import Any, Optional

from pydantic import Field, field_validator

from ..models.base import ODCSBaseModel, ValidationResult


class ComplexityLevel(str, Enum):
    """Template complexity levels for progressive learning."""
    
    BEGINNER = "beginner"
    INTERMEDIATE = "intermediate"
    ADVANCED = "advanced"


class TemplateCategory(ODCSBaseModel):
    """Template categorization metadata with hierarchical structure."""
    
    name: str = Field(..., description="Category display name")
    industry: Optional[str] = Field(None, description="Industry classification")
    use_case: str = Field(..., description="Primary use case")
    complexity_level: ComplexityLevel = Field(
        ..., description="Template complexity level"
    )
    tags: list[str] = Field(
        default_factory=list, description="Additional classification tags"
    )
    
    @field_validator('name', 'use_case')
    @classmethod
    def validate_non_empty_strings(cls, v: str) -> str:
        """Validate that required string fields are not empty."""
        if not v or not v.strip():
            raise ValueError("Field cannot be empty")
        return v.strip()
    
    @field_validator('tags')
    @classmethod
    def validate_tags(cls, v: list[str]) -> list[str]:
        """Validate and clean tags list."""
        return [tag.strip().lower() for tag in v if tag.strip()]


class UsageMetrics(ODCSBaseModel):
    """Template usage tracking metrics."""
    
    usage_count: int = Field(default=0, description="Number of times template used")
    last_used: Optional[datetime] = Field(None, description="Last usage timestamp")
    popularity_score: float = Field(
        default=0.0, description="Calculated popularity score"
    )
    user_ratings: list[float] = Field(
        default_factory=list, description="User rating scores (1-5)"
    )
    
    @field_validator('usage_count')
    @classmethod
    def validate_usage_count(cls, v: int) -> int:
        """Validate usage count is non-negative."""
        if v < 0:
            raise ValueError("Usage count cannot be negative")
        return v
    
    @field_validator('popularity_score')
    @classmethod
    def validate_popularity_score(cls, v: float) -> float:
        """Validate popularity score is within valid range."""
        if not 0.0 <= v <= 100.0:
            raise ValueError("Popularity score must be between 0.0 and 100.0")
        return v
    
    @field_validator('user_ratings')
    @classmethod
    def validate_user_ratings(cls, v: list[float]) -> list[float]:
        """Validate user ratings are within valid range."""
        for rating in v:
            if not 1.0 <= rating <= 5.0:
                raise ValueError("User ratings must be between 1.0 and 5.0")
        return v
    
    def calculate_popularity_score(self) -> float:
        """Calculate popularity score based on usage and ratings."""
        # Base score from usage count (logarithmic scaling)
        usage_score = 0.0
        if self.usage_count > 0:
            import math
            usage_score = min(50.0, 10.0 * math.log10(self.usage_count + 1))
        
        # Rating score (average rating * 10)
        rating_score = 0.0
        if self.user_ratings:
            avg_rating = sum(self.user_ratings) / len(self.user_ratings)
            rating_score = avg_rating * 10.0
        
        # Recency bonus (up to 10 points for recent usage)
        recency_score = 0.0
        if self.last_used:
            days_since_use = (datetime.now() - self.last_used).days
            recency_score = max(0.0, 10.0 - (days_since_use / 30.0))
        
        total_score = usage_score + rating_score + recency_score
        return min(100.0, total_score)
    
    def record_usage(self) -> None:
        """Record a new usage of the template."""
        self.usage_count += 1
        self.last_used = datetime.now()
        self.popularity_score = self.calculate_popularity_score()
    
    def add_rating(self, rating: float) -> None:
        """Add a user rating for the template."""
        if not 1.0 <= rating <= 5.0:
            raise ValueError("Rating must be between 1.0 and 5.0")
        
        self.user_ratings.append(rating)
        self.popularity_score = self.calculate_popularity_score()


class ODCSTemplate(ODCSBaseModel):
    """Enhanced ODCS template with metadata and usage tracking."""
    
    id: str = Field(..., description="Unique template identifier")
    name: str = Field(..., description="Template display name")
    description: str = Field(..., description="Template description")
    category: TemplateCategory = Field(..., description="Template categorization")
    content: dict[str, Any] = Field(..., description="ODCS structure content")
    version: str = Field(default="1.0.0", description="Template version")
    created_at: datetime = Field(
        default_factory=datetime.now, description="Creation timestamp"
    )
    updated_at: Optional[datetime] = Field(None, description="Last update timestamp")
    created_by: str = Field(default="system", description="Template creator")
    usage_metrics: UsageMetrics = Field(
        default_factory=UsageMetrics, description="Usage tracking metrics"
    )
    is_custom: bool = Field(
        default=False, description="Whether this is a custom user template"
    )
    base_template_id: Optional[str] = Field(
        None, description="ID of base template if this is a customization"
    )
    validation_schema: Optional[dict[str, Any]] = Field(
        None, description="Custom validation schema for template"
    )
    
    @field_validator('id', 'name')
    @classmethod
    def validate_required_strings(cls, v: str) -> str:
        """Validate required string fields are not empty."""
        if not v or not v.strip():
            raise ValueError("Field cannot be empty")
        return v.strip()
    
    @field_validator('version')
    @classmethod
    def validate_version_format(cls, v: str) -> str:
        """Validate version follows semantic versioning format."""
        import re
        if not re.match(r'^\d+\.\d+\.\d+$', v):
            raise ValueError("Version must follow semantic versioning (x.y.z)")
        return v
    
    @field_validator('content')
    @classmethod
    def validate_content_not_empty(cls, v: dict[str, Any]) -> dict[str, Any]:
        """Validate template content is not empty."""
        if not v:
            raise ValueError("Template content cannot be empty")
        return v
    
    def record_usage(self) -> None:
        """Record usage of this template."""
        self.usage_metrics.record_usage()
        self.updated_at = datetime.now()
    
    def add_rating(self, rating: float) -> None:
        """Add user rating for this template."""
        self.usage_metrics.add_rating(rating)
        self.updated_at = datetime.now()
    
    def get_popularity_score(self) -> float:
        """Get current popularity score."""
        return self.usage_metrics.popularity_score
    
    def is_popular(self, threshold: float = 50.0) -> bool:
        """Check if template is considered popular."""
        return self.usage_metrics.popularity_score >= threshold
    
    def get_average_rating(self) -> Optional[float]:
        """Get average user rating."""
        if not self.usage_metrics.user_ratings:
            return None
        return sum(self.usage_metrics.user_ratings) / len(self.usage_metrics.user_ratings)
    
    def create_custom_variant(
        self, 
        new_id: str, 
        modifications: dict[str, Any],
        created_by: str = "user"
    ) -> "ODCSTemplate":
        """Create a custom template variant from this template."""
        # Deep copy content and apply modifications
        import copy
        new_content = copy.deepcopy(self.content)
        
        # Apply modifications recursively
        def apply_modifications(target: dict, mods: dict) -> None:
            for key, value in mods.items():
                if isinstance(value, dict) and key in target and isinstance(target[key], dict):
                    apply_modifications(target[key], value)
                else:
                    target[key] = value
        
        apply_modifications(new_content, modifications)
        
        # Create new template
        custom_template = ODCSTemplate(
            id=new_id,
            name=f"{self.name} (Custom)",
            description=f"Custom variant of {self.name}",
            category=self.category,
            content=new_content,
            version="1.0.0",
            created_by=created_by,
            is_custom=True,
            base_template_id=self.id
        )
        
        return custom_template


class TemplateValidationResult(ValidationResult):
    """Extended validation result for template-specific validation."""
    
    template_id: Optional[str] = Field(None, description="Template being validated")
    schema_compliance: bool = Field(
        default=True, description="Whether template complies with ODCS schema"
    )
    structure_preserved: bool = Field(
        default=True, description="Whether original structure is preserved"
    )
    customization_valid: bool = Field(
        default=True, description="Whether customizations are valid"
    )
    
    def add_template_error(
        self,
        field_path: str,
        message: str,
        error_type: str = "template_validation",
        affects_compliance: bool = True,
        affects_structure: bool = False
    ) -> None:
        """Add template-specific validation error."""
        self.add_error(field_path, message, error_type)
        
        if affects_compliance:
            self.schema_compliance = False
        
        if affects_structure:
            self.structure_preserved = False
            self.customization_valid = False