"""
Tests for ODCSDocumentationGenerator class.

Tests ODCS-specific documentation generation from Pydantic models including
field documentation, validation rules, and business logic.
"""

import tempfile
from pathlib import Path

import pytest

from src.odcs_agent.models.minimal_contract import MinimalDataContract
from src.odcs_agent.models.odcs_models import DataContract, ContractMetadata
from src.odcs_agent.models.source import SourceConfiguration
from src.odcs_agent.templates.odcs_documentation_generator import ODCSDocumentationGenerator


@pytest.fixture
def odcs_doc_generator():
    """Create ODCSDocumentationGenerator instance."""
    return ODCSDocumentationGenerator()


class TestODCSDocumentationGenerator:
    """Test ODCSDocumentationGenerator functionality."""
    
    def test_initialization(self, odcs_doc_generator):
        """Test ODCSDocumentationGenerator initialization."""
        assert odcs_doc_generator.analyzer is not None
        assert odcs_doc_generator.doc_generator is not None
        assert len(odcs_doc_generator.core_models) > 0
        assert len(odcs_doc_generator.enum_models) > 0
        
        # Check that core ODCS models are included
        model_names = [model.__name__ for model in odcs_doc_generator.core_models]
        assert "DataContract" in model_names
        assert "MinimalDataContract" in model_names
        assert "ContractMetadata" in model_names
    
    def test_generate_field_documentation(self, odcs_doc_generator):
        """Test field documentation generation for ODCS models."""
        field_doc = odcs_doc_generator.generate_field_documentation(MinimalDataContract)
        
        # Check structure
        assert "# MinimalDataContract Fields" in field_doc
        assert "## Field Definitions" in field_doc
        
        # Check that key fields are documented
        assert "### metadata" in field_doc
        assert "### ingestion" in field_doc
        
        # Check field details
        assert "**Type**:" in field_doc
        assert "**Required**" in field_doc or "**Optional**" in field_doc
    
    def test_generate_validation_documentation(self, odcs_doc_generator):
        """Test validation documentation generation."""
        validation_doc = odcs_doc_generator.generate_validation_documentation(ContractMetadata)
        
        # Check structure
        assert "# ContractMetadata Validation Rules" in validation_doc
        assert "## Field-Level Validation" in validation_doc
        
        # Check validation details
        assert "Required Field" in validation_doc or "Minimum Length" in validation_doc
    
    def test_generate_enum_documentation(self, odcs_doc_generator):
        """Test enum documentation generation."""
        enum_doc = odcs_doc_generator.generate_enum_documentation()
        
        # Check structure
        assert "# ODCS Enumeration Values" in enum_doc
        assert "## IngestionType" in enum_doc
        assert "## IngestionMode" in enum_doc
        
        # Check enum usage descriptions
        assert "SNAPSHOT" in enum_doc
        assert "FULL" in enum_doc
        assert "INCREMENTAL" in enum_doc
    
    def test_generate_business_rules_documentation(self, odcs_doc_generator):
        """Test business rules documentation generation."""
        business_rules_doc = odcs_doc_generator.generate_business_rules_documentation()
        
        # Check structure
        assert "# ODCS Business Rules" in business_rules_doc
        assert "## MinimalDataContract Rules" in business_rules_doc
        assert "## DataContract Rules" in business_rules_doc
        
        # Check business rule content
        assert "Required Fields" in business_rules_doc
        assert "Validation Rules" in business_rules_doc
        assert "Source/Target Compatibility" in business_rules_doc
    
    def test_generate_comprehensive_documentation(self, odcs_doc_generator):
        """Test comprehensive documentation generation."""
        with tempfile.TemporaryDirectory() as temp_dir:
            output_dir = Path(temp_dir)
            
            generated_files = odcs_doc_generator.generate_comprehensive_documentation(output_dir)
            
            # Check that files were generated
            assert len(generated_files) > 0
            
            # Check for specific documentation types
            file_types = list(generated_files.keys())
            
            # Should have field documentation for core models
            assert any("_fields" in file_type for file_type in file_types)
            
            # Should have validation documentation
            assert any("_validation" in file_type for file_type in file_types)
            
            # Should have enum documentation
            assert "odcs_enums" in generated_files
            
            # Should have business rules
            assert "odcs_business_rules" in generated_files
            
            # Verify files exist and have content
            for file_path in generated_files.values():
                assert file_path.exists()
                content = file_path.read_text()
                assert len(content) > 0
    
    def test_create_odcs_reference_guide(self, odcs_doc_generator):
        """Test ODCS reference guide creation."""
        with tempfile.TemporaryDirectory() as temp_dir:
            output_dir = Path(temp_dir)
            
            guide_file = odcs_doc_generator.create_odcs_reference_guide(output_dir)
            
            # Check file was created
            assert guide_file.exists()
            
            # Check content
            content = guide_file.read_text()
            assert "# ODCS DataContract Reference Guide" in content
            assert "## Table of Contents" in content
            assert "## Core Models" in content
            assert "## Enumeration Values" in content
            assert "## Usage Examples" in content
            
            # Check that models are documented
            assert "DataContract" in content
            assert "MinimalDataContract" in content
            
            # Check that examples are included
            assert "```json" in content
    
    def test_field_documentation_completeness(self, odcs_doc_generator):
        """Test that field documentation covers all model fields."""
        for model_class in odcs_doc_generator.core_models:
            field_doc = odcs_doc_generator.generate_field_documentation(model_class)
            
            # Analyze the model to get expected fields
            analysis = odcs_doc_generator.analyzer.analyze_model(model_class)
            
            # Check that all fields are documented
            for field_name in analysis.fields.keys():
                assert f"### {field_name}" in field_doc, f"Field {field_name} not documented in {model_class.__name__}"
    
    def test_validation_documentation_completeness(self, odcs_doc_generator):
        """Test that validation documentation covers model validation."""
        for model_class in odcs_doc_generator.core_models:
            validation_doc = odcs_doc_generator.generate_validation_documentation(model_class)
            
            # Should have basic structure
            assert f"# {model_class.__name__} Validation Rules" in validation_doc
            assert "## Field-Level Validation" in validation_doc
    
    def test_documentation_consistency(self, odcs_doc_generator):
        """Test that documentation generation is consistent."""
        # Generate documentation multiple times
        doc1 = odcs_doc_generator.generate_field_documentation(MinimalDataContract)
        doc2 = odcs_doc_generator.generate_field_documentation(MinimalDataContract)
        
        # Should be identical
        assert doc1 == doc2
        
        # Same for validation documentation
        val_doc1 = odcs_doc_generator.generate_validation_documentation(ContractMetadata)
        val_doc2 = odcs_doc_generator.generate_validation_documentation(ContractMetadata)
        
        assert val_doc1 == val_doc2


class TestODCSDocumentationIntegration:
    """Integration tests for ODCS documentation generation."""
    
    def test_full_documentation_workflow(self):
        """Test complete ODCS documentation generation workflow."""
        generator = ODCSDocumentationGenerator()
        
        with tempfile.TemporaryDirectory() as temp_dir:
            output_dir = Path(temp_dir)
            
            # Generate comprehensive documentation
            files = generator.generate_comprehensive_documentation(output_dir)
            
            # Generate reference guide
            guide_file = generator.create_odcs_reference_guide(output_dir)
            
            # Verify all files exist and have reasonable content
            all_files = list(files.values()) + [guide_file]
            
            for file_path in all_files:
                assert file_path.exists()
                content = file_path.read_text()
                assert len(content) > 100  # Reasonable minimum content length
                
                # Check for markdown structure
                assert content.startswith("#")
                assert "##" in content
    
    def test_documentation_covers_all_models(self):
        """Test that documentation covers all expected ODCS models."""
        generator = ODCSDocumentationGenerator()
        
        with tempfile.TemporaryDirectory() as temp_dir:
            output_dir = Path(temp_dir)
            
            files = generator.generate_comprehensive_documentation(output_dir)
            
            # Check that all core models have documentation
            for model_class in generator.core_models:
                model_name = model_class.__name__
                
                # Should have field documentation
                field_key = f"{model_name}_fields"
                assert field_key in files, f"Missing field documentation for {model_name}"
                
                # Should have validation documentation
                validation_key = f"{model_name}_validation"
                assert validation_key in files, f"Missing validation documentation for {model_name}"
    
    def test_enum_documentation_completeness(self):
        """Test that enum documentation covers all expected enums."""
        generator = ODCSDocumentationGenerator()
        enum_doc = generator.generate_enum_documentation()
        
        # Check that all enum models are documented
        for enum_class in generator.enum_models:
            enum_name = enum_class.__name__
            assert f"## {enum_name}" in enum_doc, f"Missing documentation for enum {enum_name}"


# Property-based tests
@pytest.mark.parametrize("model_class", [MinimalDataContract, DataContract, ContractMetadata, SourceConfiguration])
def test_documentation_generation_properties(model_class):
    """Property-based test for ODCS documentation generation."""
    generator = ODCSDocumentationGenerator()
    
    # Generate field documentation
    field_doc = generator.generate_field_documentation(model_class)
    
    # Properties that should always hold
    assert len(field_doc) > 0
    assert f"# {model_class.__name__} Fields" in field_doc
    assert "## Field Definitions" in field_doc
    
    # Generate validation documentation
    validation_doc = generator.generate_validation_documentation(model_class)
    
    # Properties for validation documentation
    assert len(validation_doc) > 0
    assert f"# {model_class.__name__} Validation Rules" in validation_doc
    assert "## Field-Level Validation" in validation_doc


def test_odcs_documentation_generator_error_handling():
    """Test error handling in ODCS documentation generation."""
    generator = ODCSDocumentationGenerator()
    
    # Test with invalid model
    with pytest.raises((ValueError, AttributeError)):
        generator.generate_field_documentation(str)