"""
Property-based tests for TemplateGenerator class.

Tests correctness properties for template generation across various inputs
and scenarios using Hypothesis for comprehensive validation.
"""

import tempfile
from pathlib import Path
from typing import Any

import pytest
from hypothesis import given, strategies as st, assume
from pydantic import BaseModel, Field

from src.odcs_agent.models.minimal_contract import MinimalDataContract
from src.odcs_agent.models.odcs_models import (
    DataContract,
    ContractMetadata,
    IngestionType,
    IngestionMode,
)
from src.odcs_agent.models.source import SourceConfiguration
from src.odcs_agent.models.target import TargetConfiguration
from src.odcs_agent.models.source import SourceType
from src.odcs_agent.models.target import TargetType, StorageLayer
from src.odcs_agent.templates.generator import TemplateGenerator


class SimpleTestModel(BaseModel):
    """Simple test model for property testing."""
    
    name: str = Field(..., description="Test name field")
    value: int = Field(default=0, description="Test value field")
    active: bool = Field(default=True, description="Test boolean field")


class TestTemplateGeneratorProperties:
    """Property-based tests for TemplateGenerator."""
    
    @pytest.fixture
    def generator(self):
        """Create TemplateGenerator instance for testing."""
        return TemplateGenerator()
    
    @given(
        count=st.integers(min_value=1, max_value=20),
        industries=st.lists(
            st.sampled_from(["finance", "healthcare", "retail", "manufacturing"]),
            min_size=1,
            max_size=4,
            unique=True
        ),
        use_cases=st.lists(
            st.sampled_from([
                "batch_processing", "real_time_streaming", 
                "data_lake_ingestion", "consolidation"
            ]),
            min_size=1,
            max_size=4,
            unique=True
        )
    )
    def test_generate_examples_count_property(self, count, industries, use_cases):
        """Generated examples count matches requested count.
        
        **Validates: Requirements 3.2**
        """
        generator = TemplateGenerator()
        
        examples = generator.generate_examples(
            MinimalDataContract,
            count=count,
            industries=industries,
            use_cases=use_cases
        )
        
        # Property: Generated count should match requested count
        assert len(examples) == count
        
        # Property: All examples should be valid dictionaries
        for example in examples:
            assert isinstance(example, dict)
            assert len(example) > 0
    
    @given(
        model_class=st.sampled_from([
            MinimalDataContract,
            ContractMetadata,
            SourceConfiguration,
            TargetConfiguration
        ]),
        count=st.integers(min_value=1, max_value=10)
    )
    def test_generated_examples_validate_against_model(self, model_class, count):
        """Generated examples are valid instances of the source model.
        
        **Validates: Requirements 3.2**
        """
        generator = TemplateGenerator()
        
        examples = generator.generate_examples(model_class, count=count)
        
        # Property: All examples should validate against the source model
        for example in examples:
            try:
                # Each example should be valid for the model
                instance = model_class.model_validate(example)
                assert instance is not None
                
                # The validated instance should have the same structure
                assert isinstance(instance.model_dump(), dict)
                
            except Exception as e:
                pytest.fail(f"Generated example failed validation: {e}\nExample: {example}")
    
    @given(
        count=st.integers(min_value=2, max_value=10),
        industries=st.lists(
            st.sampled_from(["finance", "healthcare", "retail", "manufacturing"]),
            min_size=2,
            max_size=4,
            unique=True
        )
    )
    def test_examples_diversity_property(self, count, industries):
        """Generated examples are diverse and not identical.
        
        **Validates: Requirements 3.2, 3.4**
        """
        assume(count >= 2)  # Need at least 2 examples to test diversity
        
        generator = TemplateGenerator()
        
        examples = generator.generate_examples(
            MinimalDataContract,
            count=count,
            industries=industries
        )
        
        # Property: Examples should be diverse (not all identical)
        example_strings = [str(sorted(ex.items())) for ex in examples]
        unique_examples = set(example_strings)
        
        # At least some examples should be different
        assert len(unique_examples) > 1, "All generated examples are identical"
        
        # Property: Industry diversity should be reflected
        if len(industries) > 1:
            used_industries = set()
            for example in examples:
                if "additional_config" in example and "industry" in example["additional_config"]:
                    used_industries.add(example["additional_config"]["industry"])
            
            # Should use multiple industries when available
            assert len(used_industries) > 1, "Examples don't show industry diversity"
    
    @given(
        base_example=st.fixed_dictionaries({
            "metadata": st.fixed_dictionaries({
                "id": st.text(min_size=1, max_size=50),
                "owner": st.text(min_size=1, max_size=50),
                "contact": st.emails(),
                "tags": st.lists(st.text(min_size=1, max_size=20), min_size=1, max_size=5)
            }),
            "path_pattern": st.text(min_size=1, max_size=100)
        }),
        industries=st.lists(
            st.sampled_from(["finance", "healthcare", "retail", "manufacturing"]),
            min_size=1,
            max_size=4,
            unique=True
        )
    )
    def test_industry_adaptation_preserves_structure(self, base_example, industries):
        """Industry adaptation preserves original structure while updating content.
        
        **Validates: Requirements 3.4**
        """
        generator = TemplateGenerator()
        
        variants = generator.create_industry_variants(base_example, industries)
        
        # Property: Number of variants should match number of industries
        assert len(variants) == len(industries)
        
        for variant in variants:
            # Property: Structure should be preserved
            assert set(variant.keys()) == set(base_example.keys())
            
            if "metadata" in variant:
                assert set(variant["metadata"].keys()) == set(base_example["metadata"].keys())
            
            # Property: Some values should be different (industry-specific)
            if "metadata" in variant and "metadata" in base_example:
                # At least one metadata field should be different
                metadata_changed = False
                for key in ["owner", "contact", "tags"]:
                    if key in variant["metadata"] and key in base_example["metadata"]:
                        if variant["metadata"][key] != base_example["metadata"][key]:
                            metadata_changed = True
                            break
                
                assert metadata_changed, "Industry adaptation didn't change any metadata"
    
    @given(
        examples=st.lists(
            st.fixed_dictionaries({
                "id": st.text(min_size=1, max_size=50),
                "value": st.integers(),
                "active": st.booleans()
            }),
            min_size=1,
            max_size=10
        ),
        model_name=st.text(min_size=1, max_size=50, alphabet=st.characters(whitelist_categories=("Lu", "Ll", "Nd"))),
        formats=st.lists(
            st.sampled_from(["json", "yaml"]),
            min_size=1,
            max_size=2,
            unique=True
        )
    )
    def test_serialization_completeness_property(self, examples, model_name, formats):
        """Serialization produces files for all examples in all requested formats.
        
        **Validates: Requirements 3.5**
        """
        generator = TemplateGenerator()
        
        with tempfile.TemporaryDirectory() as temp_dir:
            output_dir = Path(temp_dir)
            
            result = generator.serialize_examples(
                examples,
                output_dir,
                model_name,
                formats=formats
            )
            
            # Property: Result should contain all requested formats
            assert set(result.keys()) == set(formats)
            
            # Property: Each format should have files for all examples
            for fmt in formats:
                assert len(result[fmt]) == len(examples), f"Missing files for format {fmt}"
                
                # Property: All files should exist and be readable
                for file_path in result[fmt]:
                    assert file_path.exists(), f"File {file_path} doesn't exist"
                    assert file_path.is_file(), f"Path {file_path} is not a file"
                    assert file_path.stat().st_size > 0, f"File {file_path} is empty"
    
    @given(
        source_type=st.sampled_from(list(SourceType)),
        industry=st.sampled_from(["finance", "healthcare", "retail", "manufacturing"])
    )
    def test_source_params_completeness_property(self, source_type, industry):
        """Source parameters are complete and appropriate for source type.
        
        **Validates: Requirements 3.2**
        """
        generator = TemplateGenerator()
        
        industry_ctx = generator.INDUSTRIES[industry]
        
        params = generator._generate_source_params(source_type, industry_ctx)
        
        # Property: Parameters should be a non-empty dictionary
        assert isinstance(params, dict)
        assert len(params) > 0
        
        # Property: Parameters should be appropriate for source type
        if source_type in [SourceType.SQL_SERVER, SourceType.MYSQL, SourceType.POSTGRESQL]:
            # Database sources should have connection info
            assert any(key in params for key in ["server", "host", "database"])
            assert any(key in params for key in ["username", "password"])
        elif source_type == SourceType.API:
            # API sources should have URL and authentication
            assert "base_url" in params
            assert any(key in params for key in ["api_key", "token"])
        elif source_type == SourceType.KAFKA:
            # Kafka sources should have broker and topic info
            assert any(key in params for key in ["bootstrap_servers", "brokers"])
            assert "topic" in params
        
        # Property: Industry context should be reflected in parameters
        industry_name_found = any(
            industry in str(value).lower() 
            for value in params.values() 
            if isinstance(value, str)
        )
        assert industry_name_found, f"Industry {industry} not reflected in parameters"
    
    @given(
        target_type=st.sampled_from(list(TargetType)),
        industry=st.sampled_from(["finance", "healthcare", "retail", "manufacturing"])
    )
    def test_target_params_completeness_property(self, target_type, industry):
        """Target parameters are complete and appropriate for target type.
        
        **Validates: Requirements 3.2**
        """
        generator = TemplateGenerator()
        
        industry_ctx = generator.INDUSTRIES[industry]
        
        params = generator._generate_target_params(target_type, industry_ctx)
        
        # Property: Parameters should be a dictionary (may be empty for some types)
        assert isinstance(params, dict)
        
        # Property: Parameters should be appropriate for target type
        if target_type == TargetType.AWS_S3:
            assert "bucket" in params
            assert "region" in params
        elif target_type == TargetType.AZURE_DATA_LAKE:
            assert "account_name" in params
            assert "container" in params
        elif target_type == TargetType.GCP_CLOUD_STORAGE:
            assert "bucket" in params
            assert "project_id" in params
        elif target_type == TargetType.DATABRICKS:
            assert "workspace_url" in params
            assert "catalog" in params
        
        # Property: Industry context should be reflected in non-empty parameters
        if params:  # Only check if parameters exist
            industry_name_found = any(
                industry in str(value).lower() 
                for value in params.values() 
                if isinstance(value, str)
            )
            assert industry_name_found, f"Industry {industry} not reflected in parameters"
    
    @given(
        ingestion_type=st.sampled_from(list(IngestionType)),
        ingestion_mode=st.sampled_from(list(IngestionMode))
    )
    def test_ingestion_configuration_consistency_property(self, ingestion_type, ingestion_mode):
        """Generated ingestion configurations are internally consistent.
        
        **Validates: Requirements 3.2**
        """
        generator = TemplateGenerator()
        
        # Create a use case context with the given parameters
        use_case_ctx = generator.USE_CASES["batch_processing"]
        use_case_ctx.preferred_ingestion_type = ingestion_type
        use_case_ctx.preferred_ingestion_mode = ingestion_mode
        
        industry_ctx = generator.INDUSTRIES["finance"]
        
        # Generate functional ingestion configuration
        functional_config = generator._generate_functional_ingestion(
            industry_ctx, use_case_ctx, 1
        )
        
        # Property: Configuration should contain required sections
        assert "environment" in functional_config
        assert "ingestion" in functional_config
        assert "source" in functional_config
        assert "target" in functional_config
        
        # Property: Ingestion type and mode should match
        ingestion_config = functional_config["ingestion"]
        assert ingestion_config["type"] == ingestion_type.value
        assert ingestion_config["mode"] == ingestion_mode.value
        
        # Property: Configuration should be internally consistent
        if ingestion_mode == IngestionMode.INCREMENTAL:
            # Incremental mode should have reasonable batch sizes
            if "batch_size" in ingestion_config:
                assert ingestion_config["batch_size"] > 0
    
    @given(
        count=st.integers(min_value=1, max_value=5),
        model_classes=st.lists(
            st.sampled_from([MinimalDataContract, ContractMetadata, SourceConfiguration]),
            min_size=1,
            max_size=3,
            unique=True
        )
    )
    def test_comprehensive_generation_consistency_property(self, count, model_classes):
        """Comprehensive generation produces consistent results across models.
        
        **Validates: Requirements 3.2, 3.5**
        """
        generator = TemplateGenerator()
        
        with tempfile.TemporaryDirectory() as temp_dir:
            output_dir = Path(temp_dir)
            
            # Mock generate_examples to control count
            original_method = generator.generate_examples
            
            def mock_generate_examples(model_class, **kwargs):
                return original_method(model_class, count=count)
            
            import unittest.mock
            with unittest.mock.patch.object(generator, 'generate_examples', side_effect=mock_generate_examples):
                result = generator.generate_comprehensive_examples(
                    output_dir,
                    models=model_classes
                )
            
            # Property: Results should be generated for all models
            assert len(result) == len(model_classes)
            
            for model_class in model_classes:
                model_name = model_class.__name__
                assert model_name in result
                
                # Property: Each model should have both JSON and YAML files
                model_result = result[model_name]
                assert "json" in model_result
                assert "yaml" in model_result
                
                # Property: File counts should be consistent
                assert len(model_result["json"]) == len(model_result["yaml"])
                
                # Property: Model-specific directory should exist
                model_dir = output_dir / model_name.lower()
                assert model_dir.exists()
                assert model_dir.is_dir()
    
    @given(
        industry=st.sampled_from(["finance", "healthcare", "retail", "manufacturing"]),
        use_case=st.sampled_from([
            "batch_processing", "real_time_streaming", 
            "data_lake_ingestion", "consolidation"
        ])
    )
    def test_context_consistency_property(self, industry, use_case):
        """Generated examples reflect the specified industry and use case contexts.
        
        **Validates: Requirements 3.4**
        """
        generator = TemplateGenerator()
        
        examples = generator.generate_examples(
            MinimalDataContract,
            count=1,
            industries=[industry],
            use_cases=[use_case]
        )
        
        assert len(examples) == 1
        example = examples[0]
        
        # Property: Industry context should be reflected
        if "additional_config" in example:
            assert example["additional_config"]["industry"] == industry
            assert example["additional_config"]["use_case"] == use_case
        
        # Property: Use case preferences should be reflected in ingestion config
        if "ingestion" in example:
            use_case_ctx = generator.USE_CASES[use_case]
            ingestion = example["ingestion"]
            
            # The generated type and mode should match use case preferences
            assert ingestion["type"] == use_case_ctx.preferred_ingestion_type.value
            assert ingestion["mode"] == use_case_ctx.preferred_ingestion_mode.value
        
        # Property: Industry patterns should be reflected in metadata
        if "metadata" in example:
            industry_ctx = generator.INDUSTRIES[industry]
            metadata = example["metadata"]
            
            if "owner" in metadata:
                assert metadata["owner"] == industry_ctx.data_patterns["owner"]
            if "contact" in metadata:
                assert metadata["contact"] == industry_ctx.data_patterns["contact"]