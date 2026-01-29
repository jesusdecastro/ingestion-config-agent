"""Agent-specific models for structured outputs and responses."""

from typing import Literal
from pydantic import BaseModel, Field, field_validator


class ODCSProposal(BaseModel):
    """
    ODCS DataContract proposal with guaranteed format consistency.
    
    Used with structured_output to ensure parseable, valid output.
    """
    
    content: str = Field(
        ...,
        description=(
            "Complete ODCS DataContract in valid YAML format. "
            "MUST be parseable by yaml.safe_load(). "
            "MUST include all required sections: metadata, scheduling, "
            "technical_ingestion, functional_ingestion. "
            "NO markdown code blocks, NO extra formatting, ONLY raw YAML."
        )
    )
    
    reason: str = Field(
        ...,
        description=(
            "Brief explanation (1-2 sentences) of what was generated or modified. "
            "Focus on key changes, not implementation details."
        ),
        max_length=500
    )
    
    format: Literal["yaml", "json"] = Field(
        default="yaml",
        description="Format of the content - always 'yaml' for ODCS contracts"
    )
    
    validation_passed: bool = Field(
        default=False,
        description="Whether the contract passed ODCS validation"
    )
    
    @field_validator("content")
    @classmethod
    def validate_yaml_format(cls, v: str) -> str:
        """Ensure content doesn't contain markdown code blocks."""
        import yaml
        
        # Remove markdown code blocks if present
        if v.strip().startswith("```"):
            lines = v.strip().split("\n")
            # Remove first and last lines if they're code block markers
            if lines[0].startswith("```"):
                lines = lines[1:]
            if lines and lines[-1].strip() == "```":
                lines = lines[:-1]
            v = "\n".join(lines)
        
        # Validate it's parseable YAML
        try:
            yaml.safe_load(v)
        except yaml.YAMLError as e:
            raise ValueError(f"Content must be valid YAML: {e}") from e
        
        return v.strip()
