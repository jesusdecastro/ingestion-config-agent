"""
Unit tests for PydanticModelAnalyzer.

Tests the model introspection capabilities including field analysis,
validator extraction, and documentation generation.
"""

import pytest
from enum import Enum
from typing import Optional
from pydantic import BaseModel, Field, field_validator

from src.odcs_agent.templates.analyzer import (
    PydanticModelAnalyzer,
    FieldAnalysis,
    ValidatorInfo,
    ModelAnalysis,
    ModelRelationship
)
from src.odcs_agent.models.base import ODCSBaseModel
from src.odcs_agent.models.odcs_models import (
    DataContract,
    ContractMetadata,
    IngestionType,
    IngestionMode
)
from src.odcs_agent.models.minimal_contract import (
    MinimalDataContract,
    MinimalContractMetadata
)


class TestEnum(str, Enum):
    """Test enum for analyzer testing."""
    OPTION_A = "option_a"
    OPTION_B = "option_b"


class TestModel(ODCSBaseModel):
    """Test model for analyzer testing."""
    
    required_field: str = Field(..., description="A required string field")
    optional_field: Optional[str] = Field(None, description="An optional string field")
    enum_field: TestEnum = Field(..., description="An enum field")
    list_field: list[str] = Field(default_factory=list, description="A list field")
    dict_field: dict[str, int] = Field(default_factory=dict, description="A dict field")
    constrained_field: str = Field(..., min_length=1, max_length=100, description="A constrained field")
    
    @field_validator('required_field')
    @classmethod
    def validate_required_field(cls, v):
        """Validate required field is not empty."""
        if not v.strip():
            raise ValueError("Required field cannot be empty")
        return v.strip()


class NestedModel(ODCSBaseModel):
    """Model that contains other models."""
    
    metadata: TestModel = Field(..., description="Nested test model")
    items: list[TestModel] = Field(default_factory=list, description="List of test models")


class TestPydanticModelAnalyzer:
    """Test cases for PydanticModelAnalyzer."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.analyzer = PydanticModelAnalyzer()
    
    def test_analyze_model_basic_info(self):
        """Test basic model information extraction."""
        analysis = self.analyzer.analyze_model(TestModel)
        
        assert analysis.model_name == "TestModel"
        assert "test_analyzer" in analysis.module_name  # Module name may vary in test environment
        assert "ODCSBaseModel" in analysis.base_classes
        assert analysis.docstring == "Test model for analyzer testing."
    
    def test_analyze_field_types(self):
        """Test field type analysis."""
        analysis = self.analyzer.analyze_model(TestModel)
        
        # Required string field
        required_field = analysis.fields["required_field"]
        assert required_field.name == "required_field"
        assert required_field.type_annotation == "str"
        assert required_field.is_required is True
        assert required_field.description == "A required string field"
        
        # Optional field
        optional_field = analysis.fields["optional_field"]
        assert optional_field.is_required is False
        assert optional_field.default_value is None
        
        # List field
        list_field = analysis.fields["list_field"]
        assert list_field.type_annotation == "list[str]"
        assert list_field.is_required is False
        
        # Dict field
        dict_field = analysis.fields["dict_field"]
        assert dict_field.type_annotation == "dict[str, int]"
    
    def test_analyze_enum_field(self):
        """Test enum field analysis."""
        analysis = self.analyzer.analyze_model(TestModel)
        
        enum_field = analysis.fields["enum_field"]
        assert enum_field.is_enum is True
        assert set(enum_field.enum_values) == {"option_a", "option_b"}
    
    def test_analyze_field_constraints(self):
        """Test field constraint extraction."""
        analysis = self.analyzer.analyze_model(TestModel)
        
        constrained_field = analysis.fields["constrained_field"]
        assert "min_length" in constrained_field.constraints
        assert "max_length" in constrained_field.constraints
        assert constrained_field.constraints["min_length"] == 1
        assert constrained_field.constraints["max_length"] == 100
    
    def test_extract_validators(self):
        """Test validator extraction."""
        analysis = self.analyzer.analyze_model(TestModel)
        
        assert len(analysis.validators) >= 1
        
        # Find the required_field validator
        validator = next(
            (v for v in analysis.validators if v.validator_name == "validate_required_field"),
            None
        )
        assert validator is not None
        assert "required_field" in validator.field_names
        assert "Validate required field is not empty." in validator.description
    
    def test_extract_relationships(self):
        """Test model relationship extraction."""
        analysis = self.analyzer.analyze_model(NestedModel)
        
        # Should find relationships to TestModel
        relationships = analysis.relationships
        assert len(relationships) >= 2
        
        # Check for contains relationships
        contains_rels = [r for r in relationships if r.relationship_type == "contains"]
        assert len(contains_rels) >= 2
        
        # Check specific relationships
        metadata_rel = next(
            (r for r in contains_rels if r.field_name == "metadata"),
            None
        )
        assert metadata_rel is not None
        assert metadata_rel.target_model == "TestModel"
        
        items_rel = next(
            (r for r in contains_rels if r.field_name == "items"),
            None
        )
        assert items_rel is not None
        assert items_rel.target_model == "TestModel"
    
    def test_analyze_real_odcs_model(self):
        """Test analysis of real ODCS models."""
        analysis = self.analyzer.analyze_model(MinimalDataContract)
        
        assert analysis.model_name == "MinimalDataContract"
        assert "metadata" in analysis.fields
        assert "ingestion" in analysis.fields
        
        # Check that it found the nested models
        metadata_field = analysis.fields["metadata"]
        assert metadata_field.type_annotation == "MinimalContractMetadata"
        
        # Check for custom methods
        assert "get_contract_summary" in analysis.methods
        assert "validate_business_rules" in analysis.methods
    
    def test_generate_field_documentation(self):
        """Test field documentation generation."""
        analysis = self.analyzer.analyze_model(TestModel)
        constrained_field = analysis.fields["constrained_field"]
        
        doc = self.analyzer.generate_field_documentation(constrained_field)
        
        assert "**constrained_field**" in doc
        assert "(str, required)" in doc
        assert "A constrained field" in doc
        assert "min_length: 1" in doc
        assert "max_length: 100" in doc
    
    def test_generate_enum_field_documentation(self):
        """Test enum field documentation generation."""
        analysis = self.analyzer.analyze_model(TestModel)
        enum_field = analysis.fields["enum_field"]
        
        doc = self.analyzer.generate_field_documentation(enum_field)
        
        assert "**enum_field**" in doc
        assert "Valid values:" in doc
        assert "`option_a`" in doc
        assert "`option_b`" in doc
    
    def test_generate_model_documentation(self):
        """Test complete model documentation generation."""
        analysis = self.analyzer.analyze_model(TestModel)
        
        doc = self.analyzer.generate_model_documentation(analysis)
        
        assert "# TestModel" in doc
        assert "## Description" in doc
        assert "Test model for analyzer testing." in doc
        assert "## Fields" in doc
        assert "## Validators" in doc
        assert "**required_field**" in doc
    
    def test_analyze_all_models(self):
        """Test analyzing multiple models at once."""
        models = [TestModel, NestedModel, MinimalDataContract]
        results = self.analyzer.analyze_all_models(models)
        
        assert len(results) == 3
        assert "TestModel" in results
        assert "NestedModel" in results
        assert "MinimalDataContract" in results
        
        # Check that each analysis is complete
        for analysis in results.values():
            assert isinstance(analysis, ModelAnalysis)
            assert analysis.model_name
            assert analysis.fields
    
    def test_get_model_dependencies(self):
        """Test dependency extraction."""
        # Analyze models first
        self.analyzer.analyze_model(NestedModel)
        self.analyzer.analyze_model(TestModel)
        
        dependencies = self.analyzer.get_model_dependencies("NestedModel")
        assert "TestModel" in dependencies
    
    def test_generate_dependency_graph(self):
        """Test dependency graph generation."""
        # Analyze some models
        self.analyzer.analyze_model(NestedModel)
        self.analyzer.analyze_model(TestModel)
        self.analyzer.analyze_model(MinimalDataContract)
        
        graph = self.analyzer.generate_dependency_graph()
        
        assert "NestedModel" in graph
        assert "TestModel" in graph["NestedModel"]
        assert "MinimalDataContract" in graph
    
    def test_caching_behavior(self):
        """Test that models are cached after first analysis."""
        # Analyze the same model twice
        analysis1 = self.analyzer.analyze_model(TestModel)
        analysis2 = self.analyzer.analyze_model(TestModel)
        
        # Should return the same object (cached)
        assert analysis1 is analysis2
    
    def test_invalid_model_raises_error(self):
        """Test that non-Pydantic models raise an error."""
        class NotAModel:
            pass
        
        with pytest.raises(ValueError, match="is not a Pydantic model"):
            self.analyzer.analyze_model(NotAModel)
    
    def test_unknown_model_dependencies_raises_error(self):
        """Test that getting dependencies for unknown model raises error."""
        with pytest.raises(ValueError, match="has not been analyzed"):
            self.analyzer.get_model_dependencies("UnknownModel")
    
    def test_format_type_annotation_complex_types(self):
        """Test type annotation formatting for complex types."""
        # Test with a model that has complex type annotations
        class ComplexModel(ODCSBaseModel):
            tuple_field: tuple[str, int, bool]
            nested_list: list[dict[str, list[int]]]
            optional_complex: Optional[dict[str, TestEnum]]
        
        analysis = self.analyzer.analyze_model(ComplexModel)
        
        tuple_field = analysis.fields["tuple_field"]
        assert tuple_field.type_annotation == "tuple[str, int, bool]"
        
        nested_list = analysis.fields["nested_list"]
        assert nested_list.type_annotation == "list[dict[str, list[int]]]"
    
    def test_inheritance_relationships(self):
        """Test detection of inheritance relationships."""
        class ParentModel(ODCSBaseModel):
            parent_field: str
        
        class ChildModel(ParentModel):
            child_field: str
        
        analysis = self.analyzer.analyze_model(ChildModel)
        
        # Should detect inheritance relationship
        inherit_rels = [r for r in analysis.relationships if r.relationship_type == "inherits"]
        assert len(inherit_rels) >= 1
        
        parent_rel = next(
            (r for r in inherit_rels if r.target_model == "ParentModel"),
            None
        )
        assert parent_rel is not None
    
    def test_methods_extraction(self):
        """Test extraction of custom methods."""
        analysis = self.analyzer.analyze_model(MinimalDataContract)
        
        # Should find custom methods but not private or Pydantic methods
        assert "get_contract_summary" in analysis.methods
        assert "validate_business_rules" in analysis.methods
        
        # Should not include private methods
        assert not any(method.startswith("_") for method in analysis.methods)
        
        # Should not include standard Pydantic methods
        pydantic_methods = ["model_dump", "model_validate", "model_copy"]
        for pydantic_method in pydantic_methods:
            assert pydantic_method not in analysis.methods


class TestFieldAnalysis:
    """Test cases for FieldAnalysis model."""
    
    def test_field_analysis_creation(self):
        """Test creating FieldAnalysis instances."""
        field = FieldAnalysis(
            name="test_field",
            type_annotation="str",
            description="Test field",
            is_required=True
        )
        
        assert field.name == "test_field"
        assert field.type_annotation == "str"
        assert field.description == "Test field"
        assert field.is_required is True
        assert field.is_enum is False
        assert field.enum_values == []


class TestValidatorInfo:
    """Test cases for ValidatorInfo model."""
    
    def test_validator_info_creation(self):
        """Test creating ValidatorInfo instances."""
        validator = ValidatorInfo(
            validator_name="test_validator",
            field_names=["field1", "field2"],
            validation_logic="def test_validator(cls, v): return v"
        )
        
        assert validator.validator_name == "test_validator"
        assert validator.field_names == ["field1", "field2"]
        assert "def test_validator" in validator.validation_logic


class TestModelRelationship:
    """Test cases for ModelRelationship model."""
    
    def test_model_relationship_creation(self):
        """Test creating ModelRelationship instances."""
        relationship = ModelRelationship(
            source_model="ModelA",
            target_model="ModelB",
            relationship_type="contains",
            field_name="model_b_field"
        )
        
        assert relationship.source_model == "ModelA"
        assert relationship.target_model == "ModelB"
        assert relationship.relationship_type == "contains"
        assert relationship.field_name == "model_b_field"