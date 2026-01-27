"""
Property-based tests for PydanticModelAnalyzer.

Tests correctness properties for model analysis including field analysis
accuracy and documentation generation consistency.
"""

import pytest
from hypothesis import given, strategies as st
from enum import Enum
from typing import Optional
from pydantic import BaseModel, Field

from src.odcs_agent.templates.analyzer import PydanticModelAnalyzer
from src.odcs_agent.models.base import ODCSBaseModel


# Test data generators
@st.composite
def field_names(draw):
    """Generate valid Python field names."""
    first_char = draw(st.sampled_from('abcdefghijklmnopqrstuvwxyz'))
    rest_chars = draw(st.text(
        alphabet='abcdefghijklmnopqrstuvwxyz0123456789_',
        min_size=0,
        max_size=20
    ))
    return first_char + rest_chars


@st.composite
def field_descriptions(draw):
    """Generate field descriptions."""
    return draw(st.text(min_size=1, max_size=100).filter(lambda x: x.strip()))


@st.composite
def constraint_values(draw):
    """Generate constraint values."""
    return draw(st.integers(min_value=1, max_value=1000))


class TestPydanticModelAnalyzerProperties:
    """Property-based tests for PydanticModelAnalyzer correctness."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.analyzer = PydanticModelAnalyzer()
    
    def test_field_analysis_preserves_constraints_simple(self):
        """**Validates: Requirements 3.1** - Field analysis preserves all constraints.
        
        Property: For any field with constraints, the analyzer must extract
        and preserve all constraint information accurately.
        """
        # Test with a simple, well-defined model
        class ConstrainedModel(ODCSBaseModel):
            short_field: str = Field(..., min_length=1, max_length=10, description="Short field")
            long_field: str = Field(..., min_length=50, max_length=200, description="Long field")
            number_field: int = Field(..., gt=0, le=100, description="Number field")
        
        analysis = self.analyzer.analyze_model(ConstrainedModel)
        
        # Verify short_field constraints
        short_field = analysis.fields["short_field"]
        assert short_field.description == "Short field"
        assert short_field.constraints['min_length'] == 1
        assert short_field.constraints['max_length'] == 10
        
        # Verify long_field constraints
        long_field = analysis.fields["long_field"]
        assert long_field.description == "Long field"
        assert long_field.constraints['min_length'] == 50
        assert long_field.constraints['max_length'] == 200
        
        # Verify number_field constraints
        number_field = analysis.fields["number_field"]
        assert number_field.description == "Number field"
        assert number_field.constraints['gt'] == 0
        assert number_field.constraints['le'] == 100
    
    @given(st.text(min_size=1, max_size=50))
    def test_model_analysis_completeness(self, model_name):
        """**Validates: Requirements 3.1, 3.3** - Model analysis is complete.
        
        Property: For any valid Pydantic model, the analyzer must extract
        all essential information including fields, validators, and relationships.
        """
        # Filter out invalid Python identifiers
        if not model_name.isidentifier() or model_name.startswith('_'):
            pytest.skip("Invalid Python identifier")
        
        # Create a dynamic model
        class_dict = {
            '__module__': 'test_module',
            '__qualname__': model_name,
            'test_field': Field(..., description="Test field"),
            '__annotations__': {'test_field': str}
        }
        
        DynamicModel = type(model_name, (ODCSBaseModel,), class_dict)
        
        # Analyze the model
        analysis = self.analyzer.analyze_model(DynamicModel)
        
        # Verify completeness
        assert analysis.model_name == model_name
        assert analysis.module_name is not None
        assert len(analysis.fields) > 0
        assert 'test_field' in analysis.fields
        assert isinstance(analysis.validators, list)
        assert isinstance(analysis.relationships, list)
        assert isinstance(analysis.methods, list)
    
    def test_documentation_generation_consistency(self):
        """**Validates: Requirements 3.3** - Documentation generation is consistent.
        
        Property: Generated documentation must be consistent and contain
        all analyzed field information.
        """
        # Create a test model with various field types
        class TestModel(ODCSBaseModel):
            """Test model for documentation generation."""
            
            required_field: str = Field(..., description="Required string field")
            optional_field: Optional[int] = Field(None, description="Optional integer field")
            constrained_field: str = Field(
                ..., 
                min_length=1, 
                max_length=50,
                description="Constrained string field"
            )
        
        # Analyze the model
        analysis = self.analyzer.analyze_model(TestModel)
        
        # Generate documentation
        doc = self.analyzer.generate_model_documentation(analysis)
        
        # Verify documentation consistency
        assert analysis.model_name in doc
        assert analysis.docstring in doc
        
        # Verify all fields are documented
        for field_name, field_analysis in analysis.fields.items():
            assert field_name in doc
            if field_analysis.description:
                assert field_analysis.description in doc
        
        # Verify structure
        assert "# TestModel" in doc
        assert "## Fields" in doc
        assert "## Description" in doc
    
    def test_field_documentation_accuracy(self):
        """**Validates: Requirements 3.1, 3.3** - Field documentation accuracy.
        
        Property: Field documentation must accurately reflect all field
        properties including type, constraints, and requirements.
        """
        # Create test model with various field configurations
        class TestModel(ODCSBaseModel):
            required_str: str = Field(..., description="Required string")
            optional_int: Optional[int] = Field(None, description="Optional integer")
            constrained_str: str = Field(
                ..., 
                min_length=5, 
                max_length=100,
                description="Constrained string"
            )
            list_field: list[str] = Field(default_factory=list, description="String list")
        
        analysis = self.analyzer.analyze_model(TestModel)
        
        # Test each field's documentation
        for field_name, field_analysis in analysis.fields.items():
            doc = self.analyzer.generate_field_documentation(field_analysis)
            
            # Verify field name is present
            assert field_name in doc
            
            # Verify type information
            assert field_analysis.type_annotation in doc
            
            # Verify requirement status
            if field_analysis.is_required:
                assert "required" in doc
            else:
                assert "optional" in doc
            
            # Verify description
            if field_analysis.description:
                assert field_analysis.description in doc
            
            # Verify constraints
            for constraint_name, constraint_value in field_analysis.constraints.items():
                assert f"{constraint_name}: {constraint_value}" in doc
    
    def test_relationship_detection_accuracy(self):
        """**Validates: Requirements 3.1** - Relationship detection accuracy.
        
        Property: Model relationships must be accurately detected and classified.
        """
        # Create models with relationships
        class BaseModel1(ODCSBaseModel):
            base_field: str
        
        class BaseModel2(ODCSBaseModel):
            other_field: int
        
        class ContainerModel(ODCSBaseModel):
            nested_model: BaseModel1 = Field(..., description="Nested model")
            model_list: list[BaseModel2] = Field(default_factory=list, description="Model list")
        
        class InheritedModel(BaseModel1):
            inherited_field: str
        
        # Analyze models
        container_analysis = self.analyzer.analyze_model(ContainerModel)
        inherited_analysis = self.analyzer.analyze_model(InheritedModel)
        
        # Verify container relationships
        container_rels = container_analysis.relationships
        contains_rels = [r for r in container_rels if r.relationship_type == "contains"]
        
        assert len(contains_rels) >= 2
        
        # Check specific relationships
        nested_rel = next(
            (r for r in contains_rels if r.field_name == "nested_model"), None
        )
        assert nested_rel is not None
        assert nested_rel.target_model == "BaseModel1"
        
        list_rel = next(
            (r for r in contains_rels if r.field_name == "model_list"), None
        )
        assert list_rel is not None
        assert list_rel.target_model == "BaseModel2"
        
        # Verify inheritance relationships
        inherited_rels = inherited_analysis.relationships
        inherit_rels = [r for r in inherited_rels if r.relationship_type == "inherits"]
        
        assert len(inherit_rels) >= 1
        base_rel = next(
            (r for r in inherit_rels if r.target_model == "BaseModel1"), None
        )
        assert base_rel is not None
    
    def test_caching_consistency(self):
        """**Validates: Requirements 3.1** - Caching maintains consistency.
        
        Property: Cached analysis results must be identical to fresh analysis.
        """
        class TestModel(ODCSBaseModel):
            """Test model for caching."""
            test_field: str = Field(..., description="Test field")
        
        # First analysis (fresh)
        analysis1 = self.analyzer.analyze_model(TestModel)
        
        # Second analysis (should be cached)
        analysis2 = self.analyzer.analyze_model(TestModel)
        
        # Verify they are the same object (cached)
        assert analysis1 is analysis2
        
        # Verify content consistency
        assert analysis1.model_name == analysis2.model_name
        assert analysis1.fields == analysis2.fields
        assert analysis1.validators == analysis2.validators
        assert analysis1.relationships == analysis2.relationships
    
    def test_enum_field_analysis_accuracy(self):
        """**Validates: Requirements 3.1** - Enum field analysis accuracy.
        
        Property: Enum fields must be correctly identified with all values extracted.
        """
        class TestEnum(str, Enum):
            VALUE_A = "value_a"
            VALUE_B = "value_b"
            VALUE_C = "value_c"
        
        class TestModel(ODCSBaseModel):
            enum_field: TestEnum = Field(..., description="Test enum field")
        
        analysis = self.analyzer.analyze_model(TestModel)
        enum_field = analysis.fields["enum_field"]
        
        # Verify enum detection
        assert enum_field.is_enum is True
        assert set(enum_field.enum_values) == {"value_a", "value_b", "value_c"}
        assert enum_field.type_annotation == "TestEnum"
    
    def test_dependency_graph_consistency(self):
        """**Validates: Requirements 3.1** - Dependency graph consistency.
        
        Property: Dependency graphs must accurately reflect model relationships.
        """
        class ModelA(ODCSBaseModel):
            field_a: str
        
        class ModelB(ODCSBaseModel):
            model_a: ModelA
        
        class ModelC(ODCSBaseModel):
            model_b: ModelB
            model_a_list: list[ModelA]
        
        # Analyze all models
        self.analyzer.analyze_model(ModelA)
        self.analyzer.analyze_model(ModelB)
        self.analyzer.analyze_model(ModelC)
        
        # Generate dependency graph
        graph = self.analyzer.generate_dependency_graph()
        
        # Verify dependencies
        assert "ModelA" in graph
        assert "ModelB" in graph
        assert "ModelC" in graph
        
        # ModelA should have minimal dependencies (only base class)
        assert len(graph["ModelA"]) <= 1  # May include ODCSBaseModel
        
        # ModelB should depend on ModelA (and possibly base class)
        assert "ModelA" in graph["ModelB"]
        
        # ModelC should depend on both ModelA and ModelB (and possibly base class)
        assert "ModelA" in graph["ModelC"]
        assert "ModelB" in graph["ModelC"]