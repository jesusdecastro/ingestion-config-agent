"""
Pydantic model analyzer for automatic documentation generation.

This module provides introspection capabilities for Pydantic models to extract
field definitions, validation rules, type annotations, and documentation for
automatic template and documentation generation.
"""

import inspect
from enum import Enum
from typing import Any, get_args, get_origin

from pydantic import BaseModel
from pydantic.fields import FieldInfo

from ..models.base import ODCSBaseModel


class FieldAnalysis(ODCSBaseModel):
    """Analysis result for a single Pydantic field."""
    
    name: str
    type_annotation: str
    description: str | None = None
    constraints: dict[str, Any] = {}
    default_value: Any = None
    is_required: bool = True
    is_enum: bool = False
    enum_values: list[str] = []
    examples: list[Any] = []


class ValidatorInfo(ODCSBaseModel):
    """Information about a Pydantic field validator."""
    
    validator_name: str
    field_names: list[str]
    validation_logic: str
    error_messages: list[str] = []
    description: str | None = None


class ModelRelationship(ODCSBaseModel):
    """Relationship between Pydantic models."""
    
    source_model: str
    target_model: str
    relationship_type: str  # "contains", "references", "inherits"
    field_name: str | None = None


class ModelAnalysis(ODCSBaseModel):
    """Complete analysis result for a Pydantic model."""
    
    model_name: str
    module_name: str
    base_classes: list[str]
    docstring: str | None = None
    fields: dict[str, FieldAnalysis]
    validators: list[ValidatorInfo]
    relationships: list[ModelRelationship] = []
    methods: list[str] = []
    examples: list[dict[str, Any]] = []


class PydanticModelAnalyzer:
    """Analyzes Pydantic models to extract structure and constraints."""
    
    def __init__(self):
        """Initialize the model analyzer."""
        self._analyzed_models: dict[str, ModelAnalysis] = {}
    
    def analyze_model(self, model_class: type[BaseModel]) -> ModelAnalysis:
        """Extract field definitions, validators, and documentation.
        
        :param model_class: Pydantic model class to analyze
        :returns: Complete model analysis
        """
        if not issubclass(model_class, BaseModel):
            raise ValueError(f"{model_class.__name__} is not a Pydantic model")
        
        model_name = model_class.__name__
        
        # Check if already analyzed
        if model_name in self._analyzed_models:
            return self._analyzed_models[model_name]
        
        analysis = ModelAnalysis(
            model_name=model_name,
            module_name=model_class.__module__,
            base_classes=[base.__name__ for base in model_class.__bases__],
            docstring=inspect.getdoc(model_class),
            fields={},
            validators=[],
            methods=self._extract_methods(model_class)
        )
        
        # Analyze fields
        for field_name, field_info in model_class.model_fields.items():
            field_analysis = self._analyze_field(field_name, field_info, model_class)
            analysis.fields[field_name] = field_analysis
        
        # Analyze validators
        analysis.validators = self._extract_validators(model_class)
        
        # Analyze relationships
        analysis.relationships = self._extract_relationships(model_class)
        
        # Cache the analysis
        self._analyzed_models[model_name] = analysis
        
        return analysis
    
    def _analyze_field(
        self, 
        field_name: str, 
        field_info: FieldInfo, 
        model_class: type[BaseModel]
    ) -> FieldAnalysis:
        """Analyze a single field from a Pydantic model.
        
        :param field_name: Name of the field
        :param field_info: Pydantic FieldInfo object
        :param model_class: Parent model class
        :returns: Field analysis result
        """
        # Get type annotation
        field_type = model_class.model_fields[field_name].annotation
        type_str = self._format_type_annotation(field_type)
        
        # Check if it's an enum
        is_enum = False
        enum_values = []
        if inspect.isclass(field_type) and issubclass(field_type, Enum):
            is_enum = True
            enum_values = [item.value for item in field_type]
        
        # Extract constraints from field_info.metadata (Pydantic v2)
        constraints = {}
        
        if hasattr(field_info, 'metadata') and field_info.metadata:
            for metadata_item in field_info.metadata:
                # Handle different constraint types
                constraint_type = type(metadata_item).__name__
                
                if constraint_type == 'MinLen':
                    constraints['min_length'] = metadata_item.min_length
                elif constraint_type == 'MaxLen':
                    constraints['max_length'] = metadata_item.max_length
                elif constraint_type == 'Gt':
                    constraints['gt'] = metadata_item.gt
                elif constraint_type == 'Ge':
                    constraints['ge'] = metadata_item.ge
                elif constraint_type == 'Lt':
                    constraints['lt'] = metadata_item.lt
                elif constraint_type == 'Le':
                    constraints['le'] = metadata_item.le
                elif hasattr(metadata_item, '__dict__'):
                    # Generic handling for other constraint types
                    for key, value in metadata_item.__dict__.items():
                        if value is not None and not key.startswith('_'):
                            constraints[key] = value
        
        return FieldAnalysis(
            name=field_name,
            type_annotation=type_str,
            description=field_info.description,
            constraints=constraints,
            default_value=field_info.default if field_info.default is not ... else None,
            is_required=field_info.is_required(),
            is_enum=is_enum,
            enum_values=enum_values
        )
    
    def _format_type_annotation(self, type_annotation: Any) -> str:
        """Format type annotation as a readable string.
        
        :param type_annotation: Type annotation object
        :returns: Formatted type string
        """
        if type_annotation is None:
            return "None"
        
        # Handle generic types (list, dict, etc.)
        origin = get_origin(type_annotation)
        args = get_args(type_annotation)
        
        if origin is not None:
            if origin is list:
                if args:
                    return f"list[{self._format_type_annotation(args[0])}]"
                return "list"
            elif origin is dict:
                if len(args) >= 2:
                    key_type = self._format_type_annotation(args[0])
                    value_type = self._format_type_annotation(args[1])
                    return f"dict[{key_type}, {value_type}]"
                return "dict"
            elif origin is tuple:
                if args:
                    arg_types = [self._format_type_annotation(arg) for arg in args]
                    return f"tuple[{', '.join(arg_types)}]"
                return "tuple"
            elif origin is type(None) or str(origin) == "typing.Union":
                # Handle Optional types (Union[X, None])
                if len(args) == 2 and type(None) in args:
                    non_none_type = args[0] if args[1] is type(None) else args[1]
                    return f"Optional[{self._format_type_annotation(non_none_type)}]"
                else:
                    # Handle other Union types
                    arg_types = [self._format_type_annotation(arg) for arg in args]
                    return f"Union[{', '.join(arg_types)}]"
            elif hasattr(origin, '__name__'):
                return origin.__name__
        
        # Handle union types (Optional, etc.)
        if hasattr(type_annotation, '__name__'):
            return type_annotation.__name__
        
        return str(type_annotation)
    
    def _extract_validators(self, model_class: type[BaseModel]) -> list[ValidatorInfo]:
        """Extract field validators from a Pydantic model.
        
        :param model_class: Pydantic model class
        :returns: List of validator information
        """
        validators = []
        
        # Get all class methods and check for validators
        for name, method in inspect.getmembers(model_class):
            # Check if it's a classmethod or function
            if inspect.ismethod(method) or inspect.isfunction(method):
                # For classmethods, get the underlying function
                func = method
                if hasattr(method, '__func__'):
                    func = method.__func__
                
                # Check for field_validator decorator by looking at the function's attributes
                if hasattr(func, '__pydantic_validator__'):
                    validator_info = func.__pydantic_validator__
                    
                    # Extract field names
                    field_names = []
                    if hasattr(validator_info, 'fields'):
                        field_names = list(validator_info.fields)
                    
                    # Get source code for validation logic
                    try:
                        source = inspect.getsource(func)
                    except OSError:
                        source = "Source code not available"
                    
                    validators.append(ValidatorInfo(
                        validator_name=name,
                        field_names=field_names,
                        validation_logic=source,
                        description=inspect.getdoc(func)
                    ))
                
                # Alternative check: look for field_validator in the method's qualname or annotations
                elif (name.startswith('validate_') and 
                      hasattr(func, '__annotations__') and
                      inspect.getsource(func) and 
                      '@field_validator' in inspect.getsource(func)):
                    
                    # Extract field names from the decorator (basic parsing)
                    try:
                        source = inspect.getsource(func)
                        # Look for @field_validator('field_name') pattern
                        import re
                        field_match = re.search(r"@field_validator\(['\"]([^'\"]+)['\"]", source)
                        field_names = [field_match.group(1)] if field_match else []
                        
                        validators.append(ValidatorInfo(
                            validator_name=name,
                            field_names=field_names,
                            validation_logic=source,
                            description=inspect.getdoc(func)
                        ))
                    except Exception:
                        # If parsing fails, still add the validator without field names
                        validators.append(ValidatorInfo(
                            validator_name=name,
                            field_names=[],
                            validation_logic="Source parsing failed",
                            description=inspect.getdoc(func)
                        ))
        
        return validators
    
    def _extract_relationships(self, model_class: type[BaseModel]) -> list[ModelRelationship]:
        """Extract relationships between models.
        
        :param model_class: Pydantic model class
        :returns: List of model relationships
        """
        relationships = []
        model_name = model_class.__name__
        
        # Check field types for model references
        for field_name, field_info in model_class.model_fields.items():
            field_type = field_info.annotation
            
            # Handle direct model references
            if (inspect.isclass(field_type) and 
                issubclass(field_type, BaseModel)):
                relationships.append(ModelRelationship(
                    source_model=model_name,
                    target_model=field_type.__name__,
                    relationship_type="contains",
                    field_name=field_name
                ))
            
            # Handle list of models
            origin = get_origin(field_type)
            args = get_args(field_type)
            if origin is list and args:
                inner_type = args[0]
                if (inspect.isclass(inner_type) and 
                    issubclass(inner_type, BaseModel)):
                    relationships.append(ModelRelationship(
                        source_model=model_name,
                        target_model=inner_type.__name__,
                        relationship_type="contains",
                        field_name=field_name
                    ))
        
        # Check inheritance relationships
        for base in model_class.__bases__:
            if base != BaseModel and issubclass(base, BaseModel):
                relationships.append(ModelRelationship(
                    source_model=model_name,
                    target_model=base.__name__,
                    relationship_type="inherits"
                ))
        
        return relationships
    
    def _extract_methods(self, model_class: type[BaseModel]) -> list[str]:
        """Extract custom methods from a Pydantic model.
        
        :param model_class: Pydantic model class
        :returns: List of method names
        """
        methods = []
        
        for name, method in inspect.getmembers(model_class, inspect.isfunction):
            # Skip private methods and Pydantic internal methods
            if (not name.startswith('_') and 
                not name.startswith('model_') and
                name not in ['dict', 'json', 'parse_obj', 'parse_raw']):
                methods.append(name)
        
        return methods
    
    def generate_field_documentation(self, field_analysis: FieldAnalysis) -> str:
        """Create human-readable field documentation.
        
        :param field_analysis: Field analysis result
        :returns: Formatted documentation string
        """
        doc_parts = []
        
        # Field name and type
        required_str = "required" if field_analysis.is_required else "optional"
        doc_parts.append(f"**{field_analysis.name}** ({field_analysis.type_annotation}, {required_str})")
        
        # Description
        if field_analysis.description:
            doc_parts.append(f"  {field_analysis.description}")
        
        # Enum values
        if field_analysis.is_enum and field_analysis.enum_values:
            values_str = ", ".join(f"`{v}`" for v in field_analysis.enum_values)
            doc_parts.append(f"  Valid values: {values_str}")
        
        # Constraints
        if field_analysis.constraints:
            constraints_doc = []
            for constraint, value in field_analysis.constraints.items():
                constraints_doc.append(f"{constraint}: {value}")
            if constraints_doc:
                doc_parts.append(f"  Constraints: {', '.join(constraints_doc)}")
        
        # Default value
        if field_analysis.default_value is not None:
            doc_parts.append(f"  Default: `{field_analysis.default_value}`")
        
        return "\n".join(doc_parts)
    
    def generate_model_documentation(self, analysis: ModelAnalysis) -> str:
        """Generate complete documentation for a model.
        
        :param analysis: Model analysis result
        :returns: Formatted documentation string
        """
        doc_parts = []
        
        # Model header
        doc_parts.append(f"# {analysis.model_name}")
        doc_parts.append("")
        
        # Module and inheritance info
        doc_parts.append(f"**Module:** `{analysis.module_name}`")
        if analysis.base_classes:
            base_classes_str = ", ".join(f"`{cls}`" for cls in analysis.base_classes)
            doc_parts.append(f"**Inherits from:** {base_classes_str}")
        doc_parts.append("")
        
        # Docstring
        if analysis.docstring:
            doc_parts.append("## Description")
            doc_parts.append("")
            doc_parts.append(analysis.docstring)
            doc_parts.append("")
        
        # Fields
        if analysis.fields:
            doc_parts.append("## Fields")
            doc_parts.append("")
            for field_name, field_analysis in analysis.fields.items():
                field_doc = self.generate_field_documentation(field_analysis)
                doc_parts.append(field_doc)
                doc_parts.append("")
        
        # Validators
        if analysis.validators:
            doc_parts.append("## Validators")
            doc_parts.append("")
            for validator in analysis.validators:
                doc_parts.append(f"### {validator.validator_name}")
                if validator.field_names:
                    fields_str = ", ".join(f"`{f}`" for f in validator.field_names)
                    doc_parts.append(f"**Validates fields:** {fields_str}")
                if validator.description:
                    doc_parts.append(f"{validator.description}")
                doc_parts.append("")
        
        # Methods
        if analysis.methods:
            doc_parts.append("## Methods")
            doc_parts.append("")
            for method in analysis.methods:
                doc_parts.append(f"- `{method}()`")
            doc_parts.append("")
        
        # Relationships
        if analysis.relationships:
            doc_parts.append("## Relationships")
            doc_parts.append("")
            for rel in analysis.relationships:
                if rel.relationship_type == "contains":
                    doc_parts.append(f"- Contains `{rel.target_model}` in field `{rel.field_name}`")
                elif rel.relationship_type == "inherits":
                    doc_parts.append(f"- Inherits from `{rel.target_model}`")
            doc_parts.append("")
        
        return "\n".join(doc_parts)
    
    def analyze_all_models(self, models: list[type[BaseModel]]) -> dict[str, ModelAnalysis]:
        """Analyze multiple models and return complete analysis.
        
        :param models: List of Pydantic model classes
        :returns: Dictionary mapping model names to analysis results
        """
        results = {}
        
        for model_class in models:
            analysis = self.analyze_model(model_class)
            results[analysis.model_name] = analysis
        
        return results
    
    def get_model_dependencies(self, model_name: str) -> list[str]:
        """Get list of models that this model depends on.
        
        :param model_name: Name of the model
        :returns: List of dependency model names
        """
        if model_name not in self._analyzed_models:
            raise ValueError(f"Model {model_name} has not been analyzed")
        
        analysis = self._analyzed_models[model_name]
        dependencies = []
        
        for relationship in analysis.relationships:
            if (relationship.source_model == model_name and 
                relationship.relationship_type in ["contains", "inherits"]):
                dependencies.append(relationship.target_model)
        
        return dependencies
    
    def generate_dependency_graph(self) -> dict[str, list[str]]:
        """Generate dependency graph for all analyzed models.
        
        :returns: Dictionary mapping model names to their dependencies
        """
        graph = {}
        
        for model_name in self._analyzed_models:
            graph[model_name] = self.get_model_dependencies(model_name)
        
        return graph