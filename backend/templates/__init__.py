"""
Template system for ODCS DataContract templates and examples.

This module manages predefined templates, custom templates, and
example configurations for different use cases and industries.
"""

from .analyzer import FieldAnalysis, ModelAnalysis, PydanticModelAnalyzer
from .documentation_generator import DocumentationGenerator
from .generator import IndustryContext, TemplateGenerator, UseCaseContext
from .manager import TemplateManager
from .models import (
    ComplexityLevel,
    ODCSTemplate,
    TemplateCategory,
    TemplateValidationResult,
    UsageMetrics,
)

__all__ = [
    "ComplexityLevel",
    "DocumentationGenerator",
    "FieldAnalysis",
    "IndustryContext",
    "ModelAnalysis",
    "ODCSTemplate",
    "PydanticModelAnalyzer",
    "TemplateCategory",
    "TemplateGenerator",
    "TemplateManager",
    "TemplateValidationResult",
    "UsageMetrics",
    "UseCaseContext",
]
