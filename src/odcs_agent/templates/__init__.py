"""
Template system for ODCS DataContract templates and examples.

This module manages predefined templates, custom templates, and
example configurations for different use cases and industries.
"""

from .analyzer import PydanticModelAnalyzer, ModelAnalysis, FieldAnalysis
from .documentation_generator import DocumentationGenerator
from .generator import TemplateGenerator, IndustryContext, UseCaseContext
from .manager import TemplateManager
from .models import (
    ComplexityLevel,
    TemplateCategory,
    UsageMetrics,
    ODCSTemplate,
    TemplateValidationResult
)

__all__ = [
    "PydanticModelAnalyzer",
    "ModelAnalysis", 
    "FieldAnalysis",
    "DocumentationGenerator",
    "TemplateGenerator",
    "IndustryContext",
    "UseCaseContext",
    "TemplateManager",
    "ComplexityLevel",
    "TemplateCategory", 
    "UsageMetrics",
    "ODCSTemplate",
    "TemplateValidationResult",
]
