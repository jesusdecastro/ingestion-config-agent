"""
Tests for DocumentationGenerator class.

Tests automatic documentation generation from Pydantic models including
section docs, validation guides, and cross-references.
"""

import json
import tempfile
from pathlib import Path
from typing import Optional

import pytest
from pydantic import BaseModel, Field

from src.odcs_agent.templates.documentation_generator import DocumentationGenerator
from src.odcs_agent.templates.analyzer import PydanticModelAnalyzer


# Test models for documentation generation
class SimpleModel(BaseModel):
    """Simple test model for documentation."""
    
    name: str = Field(..., description="Name of the item")
    value: int = Field(default=0, ge=0, le=100, description="Numeric value")
    active: bool = Field(default=True, description="Whether item is active")


class ComplexModel(BaseModel):
    """Complex test model with various field types."""
    
    id: str = Field(..., min_length=3, max_length=50, description="Unique identifier")
    tags: list[str] = Field(default_factory=list, description="List of tags")
    metadata: dict[str, str] = Field(default_factory=dict, description="Additional metadata")
    simple: Optional[SimpleModel] = Field(default=None, description="Related simple model")


@pytest.fixture
def doc_generator():
    """Create DocumentationGenerator instance."""
    return DocumentationGenerator()


@pytest.fixture
def analyzer():
    """Create PydanticModelAnalyzer instance."""
    return PydanticModelAnalyzer()


class TestDocumentationGenerator:
    """Test DocumentationGenerator functionality."""
    
    def test_initialization(self):
        """Test DocumentationGenerator initialization."""
        # Test with default analyzer
        generator = DocumentationGenerator()
        assert generator.analyzer is not None
        
        # Test with custom analyzer
        custom_analyzer = PydanticModelAnalyzer()
        generator = DocumentationGenerator(analyzer=custom_analyzer)
        assert generator.analyzer is custom_analyzer
    
    def test_generate_section_docs_simple_model(self, doc_generator):
        """Test section documentation generation for simple model."""
        docs = doc_generator.generate_section_docs(SimpleModel)
        
        # Check basic structure
        assert "# SimpleModel" in docs
        assert "## Fields" in docs
        assert "## Example" in docs
        
        # Check field documentation
        assert "### name" in docs
        assert "Name of the item" in docs
        assert "Required" in docs
        
        assert "### value" in docs
        assert "Numeric value" in docs
        assert "Optional" in docs
        
        # Check example JSON
        assert "```json" in docs
        assert '"name":' in docs
        assert '"value":' in docs
    
    def test_generate_section_docs_complex_model(self, doc_generator):
        """Test section documentation generation for complex model."""
        docs = doc_generator.generate_section_docs(ComplexModel)
        
        # Check structure
        assert "# ComplexModel" in docs
        assert "## Fields" in docs
        
        # Check field constraints
        assert "min_length: 3" in docs
        assert "max_length: 50" in docs
        
        # Check field types
        assert "list[str]" in docs
        assert "dict[str, str]" in docs
    
    def test_generate_section_docs_invalid_model(self, doc_generator):
        """Test error handling for invalid model."""
        class NotPydanticModel:
            pass
        
        with pytest.raises(ValueError, match="is not a Pydantic model"):
            doc_generator.generate_section_docs(NotPydanticModel)
    
    def test_create_validation_guide_simple_model(self, doc_generator):
        """Test validation guide generation for simple model."""
        guide = doc_generator.create_validation_guide(SimpleModel)
        
        # Check structure
        assert "# SimpleModel Validation Guide" in guide
        assert "## Field Validation" in guide
        assert "## Troubleshooting" in guide
        
        # Check field validation details
        assert "### name" in guide
        assert "**Required field**" in guide
        
        assert "### value" in guide
        assert "**Optional field**" in guide
        assert "ge: 0" in guide
        assert "le: 100" in guide
        
        # Check common errors
        assert "**Common Validation Errors:**" in guide
        assert "Missing field" in guide
        assert "Invalid type" in guide
    
    def test_create_validation_guide_complex_model(self, doc_generator):
        """Test validation guide generation for complex model."""
        guide = doc_generator.create_validation_guide(ComplexModel)
        
        # Check constraint documentation
        assert "min_length: 3" in guide
        assert "max_length: 50" in guide
        
        # Check error descriptions
        assert "Too short" in guide
        assert "Too long" in guide
    
    def test_generate_cross_references(self, doc_generator):
        """Test cross-reference generation between models."""
        models = [SimpleModel, ComplexModel]
        cross_refs = doc_generator.generate_cross_references(models)
        
        # Check structure
        assert "# ODCS Model Cross-References" in cross_refs
        assert "## Model Relationships" in cross_refs
        assert "## Common Usage Patterns" in cross_refs
        
        # Check model sections
        assert "### SimpleModel" in cross_refs
        assert "### ComplexModel" in cross_refs
        
        # Check reference detection
        assert "SimpleModel" in cross_refs  # ComplexModel references SimpleModel
    
    def test_create_comprehensive_docs(self, doc_generator):
        """Test comprehensive documentation generation."""
        models = [SimpleModel, ComplexModel]
        
        with tempfile.TemporaryDirectory() as temp_dir:
            output_dir = Path(temp_dir)
            
            generated_files = doc_generator.create_comprehensive_docs(models, output_dir)
            
            # Check that files were generated
            assert len(generated_files) > 0
            
            # Check specific files
            expected_files = [
                "SimpleModel_section",
                "SimpleModel_validation", 
                "ComplexModel_section",
                "ComplexModel_validation",
                "cross_references"
            ]
            
            for expected in expected_files:
                assert expected in generated_files
                assert generated_files[expected].exists()
                
                # Check file content is not empty
                content = generated_files[expected].read_text()
                assert len(content) > 0
    
    def test_generate_field_section(self, doc_generator, analyzer):
        """Test field section generation."""
        analysis = analyzer.analyze_model(SimpleModel)
        name_field = analysis.fields["name"]
        
        field_section = doc_generator._generate_field_section(name_field)
        
        # Check field documentation structure
        assert "### name" in field_section
        assert "**Type:**" in field_section
        assert "Required" in field_section
        assert "Name of the item" in field_section
    
    def test_generate_example_json(self, doc_generator, analyzer):
        """Test example JSON generation."""
        analysis = analyzer.analyze_model(SimpleModel)
        example_json = doc_generator._generate_example_json(analysis)
        
        # Parse and validate JSON
        example = json.loads(example_json)
        
        # Check expected fields
        assert "name" in example
        assert "value" in example
        assert "active" in example
        
        # Check types
        assert isinstance(example["name"], str)
        assert isinstance(example["value"], int)
        assert isinstance(example["active"], bool)
    
    def test_generate_common_errors_required_field(self, doc_generator, analyzer):
        """Test common error generation for required fields."""
        analysis = analyzer.analyze_model(SimpleModel)
        name_field = analysis.fields["name"]
        
        errors = doc_generator._generate_common_errors(name_field)
        
        assert "Missing field" in errors
        assert "Invalid type" in errors
        assert "string" in errors
    
    def test_generate_common_errors_constrained_field(self, doc_generator, analyzer):
        """Test common error generation for constrained fields."""
        analysis = analyzer.analyze_model(SimpleModel)
        value_field = analysis.fields["value"]
        
        errors = doc_generator._generate_common_errors(value_field)
        
        assert "Invalid type" in errors
        assert "integer" in errors
        assert ">= 0" in errors
        assert "<= 100" in errors
    
    def test_find_model_references(self, doc_generator, analyzer):
        """Test model reference detection."""
        analysis = analyzer.analyze_model(ComplexModel)
        models = [SimpleModel, ComplexModel]
        
        references = doc_generator._find_model_references(analysis, models)
        
        # ComplexModel should reference SimpleModel through the 'simple' field
        assert "SimpleModel" in references
        assert "simple" in references["SimpleModel"]


class TestDocumentationGeneratorIntegration:
    """Integration tests for DocumentationGenerator."""
    
    def test_full_documentation_workflow(self):
        """Test complete documentation generation workflow."""
        generator = DocumentationGenerator()
        models = [SimpleModel, ComplexModel]
        
        with tempfile.TemporaryDirectory() as temp_dir:
            output_dir = Path(temp_dir)
            
            # Generate comprehensive documentation
            files = generator.create_comprehensive_docs(models, output_dir)
            
            # Verify all expected files exist and have content
            for file_path in files.values():
                assert file_path.exists()
                content = file_path.read_text()
                assert len(content) > 100  # Reasonable minimum content length
                
                # Check for markdown structure
                assert content.startswith("#")
                assert "##" in content
    
    def test_documentation_consistency(self):
        """Test that documentation is consistent across multiple generations."""
        generator = DocumentationGenerator()
        
        # Generate documentation multiple times
        docs1 = generator.generate_section_docs(SimpleModel)
        docs2 = generator.generate_section_docs(SimpleModel)
        
        # Should be identical
        assert docs1 == docs2
        
        # Generate validation guides multiple times
        guide1 = generator.create_validation_guide(SimpleModel)
        guide2 = generator.create_validation_guide(SimpleModel)
        
        # Should be identical
        assert guide1 == guide2


# Property-based tests
@pytest.mark.parametrize("model_class", [SimpleModel, ComplexModel])
def test_documentation_generation_properties(model_class):
    """Property-based test for documentation generation."""
    generator = DocumentationGenerator()
    
    # Generate section documentation
    section_docs = generator.generate_section_docs(model_class)
    
    # Properties that should always hold
    assert len(section_docs) > 0
    assert f"# {model_class.__name__}" in section_docs
    assert "## Fields" in section_docs
    assert "## Example" in section_docs
    assert "```json" in section_docs
    
    # Generate validation guide
    validation_guide = generator.create_validation_guide(model_class)
    
    # Properties for validation guide
    assert len(validation_guide) > 0
    assert f"# {model_class.__name__} Validation Guide" in validation_guide
    assert "## Field Validation" in validation_guide
    assert "## Troubleshooting" in validation_guide


def test_documentation_generator_error_handling():
    """Test error handling in documentation generation."""
    generator = DocumentationGenerator()
    
    # Test with None
    with pytest.raises(ValueError):
        generator.generate_section_docs(None)
    
    # Test with non-model class
    with pytest.raises(ValueError):
        generator.generate_section_docs(str)