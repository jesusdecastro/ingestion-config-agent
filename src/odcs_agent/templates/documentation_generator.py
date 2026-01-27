"""
Documentation generator for automatic ODCS documentation creation.

Creates structured documentation from Pydantic models including field
descriptions, validation rules, and cross-references.
"""

import logging
from pathlib import Path
from typing import Any, Type

from pydantic import BaseModel

from .analyzer import PydanticModelAnalyzer, ModelAnalysis, FieldAnalysis

logger = logging.getLogger(__name__)


class DocumentationGenerator:
    """Creates structured documentation from Pydantic models."""
    
    def __init__(self, analyzer: PydanticModelAnalyzer | None = None):
        """Initialize documentation generator.
        
        :param analyzer: Model analyzer instance for introspection
        """
        self.analyzer = analyzer or PydanticModelAnalyzer()
        logger.info("DocumentationGenerator initialized")
    
    def generate_section_docs(self, model_class: Type[BaseModel]) -> str:
        """Create markdown documentation for ODCS section.
        
        :param model_class: Pydantic model class to document
        :returns: Formatted markdown documentation
        """
        if model_class is None or not isinstance(model_class, type) or not issubclass(model_class, BaseModel):
            raise ValueError(f"{model_class} is not a Pydantic model")
        
        analysis = self.analyzer.analyze_model(model_class)
        
        doc_parts = []
        
        # Header
        doc_parts.append(f"# {model_class.__name__}")
        doc_parts.append("")
        
        # Description
        if analysis.docstring:
            doc_parts.append("## Description")
            doc_parts.append("")
            doc_parts.append(analysis.docstring)
            doc_parts.append("")
        
        # Fields section
        if analysis.fields:
            doc_parts.append("## Fields")
            doc_parts.append("")
            
            for field_name, field_analysis in analysis.fields.items():
                field_doc = self._generate_field_section(field_analysis)
                doc_parts.append(field_doc)
                doc_parts.append("")
        
        # Validation rules
        if analysis.validators:
            doc_parts.append("## Validation Rules")
            doc_parts.append("")
            
            for validator in analysis.validators:
                doc_parts.append(f"### {validator.validator_name}")
                if validator.description:
                    doc_parts.append(validator.description)
                else:
                    doc_parts.append(f"Validates: {', '.join(validator.field_names)}")
                doc_parts.append("")
        
        # Examples section
        doc_parts.append("## Example")
        doc_parts.append("")
        doc_parts.append("```json")
        doc_parts.append(self._generate_example_json(analysis))
        doc_parts.append("```")
        doc_parts.append("")
        
        result = "\n".join(doc_parts)
        logger.info("Generated section documentation for %s (%d lines)",
                   model_class.__name__, len(doc_parts))
        
        return result
    
    def create_validation_guide(self, model_class: Type[BaseModel]) -> str:
        """Generate validation rules and error explanations.
        
        :param model_class: Pydantic model class to document
        :returns: Formatted validation guide
        """
        if model_class is None or not isinstance(model_class, type) or not issubclass(model_class, BaseModel):
            raise ValueError(f"{model_class} is not a Pydantic model")
        
        analysis = self.analyzer.analyze_model(model_class)
        
        doc_parts = []
        
        # Header
        doc_parts.append(f"# {model_class.__name__} Validation Guide")
        doc_parts.append("")
        
        # Overview
        doc_parts.append("## Overview")
        doc_parts.append("")
        doc_parts.append(f"This guide explains the validation rules for {model_class.__name__} "
                        "and provides solutions for common validation errors.")
        doc_parts.append("")
        
        # Field validation
        doc_parts.append("## Field Validation")
        doc_parts.append("")
        
        for field_name, field_analysis in analysis.fields.items():
            # Include all fields in validation guide
            doc_parts.append(f"### {field_name}")
            doc_parts.append("")
            
            # Required/optional status
            if field_analysis.is_required:
                doc_parts.append("**Required field**")
            else:
                doc_parts.append("**Optional field**")
            doc_parts.append("")
            
            # Type information
            doc_parts.append(f"**Type:** `{field_analysis.type_annotation}`")
            doc_parts.append("")
            
            # Constraints
            if field_analysis.constraints:
                doc_parts.append("**Constraints:**")
                for constraint, value in field_analysis.constraints.items():
                    doc_parts.append(f"- {constraint}: {value}")
                doc_parts.append("")
            
            # Common errors
            doc_parts.append("**Common Validation Errors:**")
            doc_parts.append(self._generate_common_errors(field_analysis))
            doc_parts.append("")
        
        # Model-level validation
        if analysis.validators:
            doc_parts.append("## Model-Level Validation")
            doc_parts.append("")
            
            for validator in analysis.validators:
                doc_parts.append(f"### {validator.validator_name}")
                doc_parts.append("")
                
                if validator.description:
                    doc_parts.append(validator.description)
                else:
                    doc_parts.append(f"Validates relationships between: {', '.join(validator.field_names)}")
                
                doc_parts.append("")
                doc_parts.append("**Potential Issues:**")
                doc_parts.append(self._generate_validator_errors(validator))
                doc_parts.append("")
        
        # Troubleshooting section
        doc_parts.append("## Troubleshooting")
        doc_parts.append("")
        doc_parts.append("### General Tips")
        doc_parts.append("")
        doc_parts.append("1. **Check required fields**: Ensure all required fields are provided")
        doc_parts.append("2. **Validate data types**: Ensure field values match expected types")
        doc_parts.append("3. **Review constraints**: Check that values meet field constraints")
        doc_parts.append("4. **Test incrementally**: Validate sections individually before combining")
        doc_parts.append("")
        
        result = "\n".join(doc_parts)
        logger.info("Generated validation guide for %s (%d lines)",
                   model_class.__name__, len(doc_parts))
        
        return result
    
    def generate_cross_references(
        self,
        models: list[Type[BaseModel]]
    ) -> str:
        """Generate cross-reference documentation between models.
        
        :param models: List of model classes to cross-reference
        :returns: Cross-reference documentation
        """
        doc_parts = []
        
        # Header
        doc_parts.append("# ODCS Model Cross-References")
        doc_parts.append("")
        
        # Overview
        doc_parts.append("## Overview")
        doc_parts.append("")
        doc_parts.append("This document shows relationships and dependencies between ODCS models.")
        doc_parts.append("")
        
        # Model relationships
        doc_parts.append("## Model Relationships")
        doc_parts.append("")
        
        for model_class in models:
            analysis = self.analyzer.analyze_model(model_class)
            
            doc_parts.append(f"### {model_class.__name__}")
            doc_parts.append("")
            
            # Find references to other models
            references = self._find_model_references(analysis, models)
            
            if references:
                doc_parts.append("**References:**")
                for ref_model, ref_fields in references.items():
                    doc_parts.append(f"- {ref_model}: {', '.join(ref_fields)}")
                doc_parts.append("")
            else:
                doc_parts.append("No direct references to other models.")
                doc_parts.append("")
        
        # Usage patterns
        doc_parts.append("## Common Usage Patterns")
        doc_parts.append("")
        doc_parts.append("### DataContract Composition")
        doc_parts.append("")
        doc_parts.append("```")
        doc_parts.append("DataContract")
        doc_parts.append("├── ContractMetadata")
        doc_parts.append("├── SchedulingConfig")
        doc_parts.append("├── TechnicalIngestion")
        doc_parts.append("│   ├── SourceConfiguration")
        doc_parts.append("│   └── TargetConfiguration")
        doc_parts.append("└── FunctionalIngestion")
        doc_parts.append("```")
        doc_parts.append("")
        
        result = "\n".join(doc_parts)
        logger.info("Generated cross-references for %d models (%d lines)",
                   len(models), len(doc_parts))
        
        return result
    
    def create_comprehensive_docs(
        self,
        models: list[Type[BaseModel]],
        output_dir: Path
    ) -> dict[str, Path]:
        """Create comprehensive documentation for all models.
        
        :param models: List of model classes to document
        :param output_dir: Output directory for documentation files
        :returns: Dictionary mapping doc types to file paths
        """
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)
        
        generated_files = {}
        
        # Generate individual model documentation
        for model_class in models:
            try:
                # Section documentation
                section_doc = self.generate_section_docs(model_class)
                section_file = output_dir / f"{model_class.__name__.lower()}_section.md"
                
                with open(section_file, 'w', encoding='utf-8') as f:
                    f.write(section_doc)
                
                generated_files[f"{model_class.__name__}_section"] = section_file
                
                # Validation guide
                validation_doc = self.create_validation_guide(model_class)
                validation_file = output_dir / f"{model_class.__name__.lower()}_validation.md"
                
                with open(validation_file, 'w', encoding='utf-8') as f:
                    f.write(validation_doc)
                
                generated_files[f"{model_class.__name__}_validation"] = validation_file
                
            except Exception as exc:
                logger.error("Failed to generate documentation for %s: %s",
                           model_class.__name__, exc)
                continue
        
        # Generate cross-references
        try:
            cross_ref_doc = self.generate_cross_references(models)
            cross_ref_file = output_dir / "cross_references.md"
            
            with open(cross_ref_file, 'w', encoding='utf-8') as f:
                f.write(cross_ref_doc)
            
            generated_files["cross_references"] = cross_ref_file
            
        except Exception as exc:
            logger.error("Failed to generate cross-references: %s", exc)
        
        logger.info("Generated comprehensive documentation: %d files in %s",
                   len(generated_files), output_dir)
        
        return generated_files
    
    def _generate_field_section(self, field_analysis: FieldAnalysis) -> str:
        """Generate documentation section for a single field."""
        parts = []
        
        # Field header
        parts.append(f"### {field_analysis.name}")
        parts.append("")
        
        # Type and requirement status
        required_text = "Required" if field_analysis.is_required else "Optional"
        parts.append(f"**Type:** `{field_analysis.type_annotation}` ({required_text})")
        parts.append("")
        
        # Description
        if field_analysis.description:
            parts.append(field_analysis.description)
            parts.append("")
        
        # Enum values
        if field_analysis.is_enum and field_analysis.enum_values:
            parts.append("**Possible values:**")
            for value in field_analysis.enum_values:
                parts.append(f"- `{value}`")
            parts.append("")
        
        # Constraints
        if field_analysis.constraints:
            parts.append("**Constraints:**")
            for constraint, value in field_analysis.constraints.items():
                parts.append(f"- {constraint}: {value}")
            parts.append("")
        
        # Examples
        if field_analysis.examples:
            parts.append("**Examples:**")
            for example in field_analysis.examples[:3]:  # Limit to 3 examples
                parts.append(f"- `{example}`")
            parts.append("")
        
        return "\n".join(parts)
    
    def _generate_example_json(self, analysis: ModelAnalysis) -> str:
        """Generate example JSON for the model."""
        example = {}
        
        for field_name, field_analysis in analysis.fields.items():
            if field_analysis.is_enum and field_analysis.enum_values:
                example[field_name] = field_analysis.enum_values[0]
            elif "str" in field_analysis.type_annotation:
                example[field_name] = f"example_{field_name}"
            elif "int" in field_analysis.type_annotation:
                example[field_name] = 123
            elif "bool" in field_analysis.type_annotation:
                example[field_name] = True
            elif "list" in field_analysis.type_annotation:
                example[field_name] = ["item1", "item2"]
            elif "dict" in field_analysis.type_annotation:
                example[field_name] = {"key": "value"}
            elif not field_analysis.is_required:
                # Optional field - show as null
                example[field_name] = None
            else:
                example[field_name] = f"<{field_analysis.type_annotation}>"
        
        import json
        return json.dumps(example, indent=2)
    
    def _generate_common_errors(self, field_analysis: FieldAnalysis) -> str:
        """Generate common validation errors for a field."""
        errors = []
        
        if field_analysis.is_required:
            errors.append("- **Missing field**: Field is required but not provided")
        
        if "str" in field_analysis.type_annotation:
            errors.append("- **Invalid type**: Value must be a string")
            
            if "min_length" in field_analysis.constraints:
                min_len = field_analysis.constraints["min_length"]
                errors.append(f"- **Too short**: String must be at least {min_len} characters")
            
            if "max_length" in field_analysis.constraints:
                max_len = field_analysis.constraints["max_length"]
                errors.append(f"- **Too long**: String must be at most {max_len} characters")
        
        elif "int" in field_analysis.type_annotation:
            errors.append("- **Invalid type**: Value must be an integer")
            
            if "ge" in field_analysis.constraints:
                min_val = field_analysis.constraints["ge"]
                errors.append(f"- **Too small**: Value must be >= {min_val}")
            
            if "le" in field_analysis.constraints:
                max_val = field_analysis.constraints["le"]
                errors.append(f"- **Too large**: Value must be <= {max_val}")
        
        elif field_analysis.is_enum:
            errors.append("- **Invalid value**: Must be one of the allowed enum values")
        
        if not errors:
            errors.append("- **Invalid type**: Value does not match expected type")
        
        return "\n".join(errors)
    
    def _generate_validator_errors(self, validator) -> str:
        """Generate potential validation errors for a validator."""
        errors = [
            f"- **{validator.validator_name} validation failed**: Check that {', '.join(validator.field_names)} are properly configured",
            "- **Business rule violation**: Ensure field combinations follow business logic",
            "- **Cross-field dependency**: Verify that related fields are consistent"
        ]
        
        return "\n".join(errors)
    
    def _find_model_references(
        self,
        analysis: ModelAnalysis,
        all_models: list[Type[BaseModel]]
    ) -> dict[str, list[str]]:
        """Find references to other models in field types."""
        references = {}
        model_names = {model.__name__ for model in all_models}
        
        for field_name, field_analysis in analysis.fields.items():
            # Check if field type references another model
            for model_name in model_names:
                if model_name in field_analysis.type_annotation and model_name != analysis.model_name:
                    if model_name not in references:
                        references[model_name] = []
                    references[model_name].append(field_name)
        
        return references