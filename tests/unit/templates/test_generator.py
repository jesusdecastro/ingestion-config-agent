"""
Unit tests for TemplateGenerator class.

Tests the automatic generation of realistic ODCS examples from Pydantic models
with industry-specific variants and use case adaptations.
"""

import json
import tempfile
from pathlib import Path
from unittest.mock import Mock, patch

import pytest
import yaml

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
from src.odcs_agent.templates.analyzer import PydanticModelAnalyzer
from src.odcs_agent.templates.generator import (
    TemplateGenerator,
    IndustryContext,
    UseCaseContext,
)


class TestIndustryContext:
    """Test IndustryContext class."""
    
    def test_industry_context_creation(self):
        """Test creating industry context with all parameters."""
        context = IndustryContext(
            name="finance",
            typical_sources=[SourceType.SQL_SERVER],
            typical_targets=[TargetType.AWS_S3],
            common_tables=["trades"],
            data_patterns={"owner": "trading-team"}
        )
        
        assert context.name == "finance"
        assert context.typical_sources == [SourceType.SQL_SERVER]
        assert context.typical_targets == [TargetType.AWS_S3]
        assert context.common_tables == ["trades"]
        assert context.data_patterns == {"owner": "trading-team"}


class TestUseCaseContext:
    """Test UseCaseContext class."""
    
    def test_use_case_context_creation(self):
        """Test creating use case context with all parameters."""
        context = UseCaseContext(
            name="batch_processing",
            preferred_ingestion_type=IngestionType.SNAPSHOT,
            preferred_ingestion_mode=IngestionMode.FULL,
            typical_schedule="0 2 * * *",
            description="Daily batch processing"
        )
        
        assert context.name == "batch_processing"
        assert context.preferred_ingestion_type == IngestionType.SNAPSHOT
        assert context.preferred_ingestion_mode == IngestionMode.FULL
        assert context.typical_schedule == "0 2 * * *"
        assert context.description == "Daily batch processing"


class TestTemplateGenerator:
    """Test TemplateGenerator class."""
    
    @pytest.fixture
    def generator(self):
        """Create TemplateGenerator instance for testing."""
        return TemplateGenerator()
    
    @pytest.fixture
    def mock_analyzer(self):
        """Create mock analyzer for testing."""
        return Mock(spec=PydanticModelAnalyzer)
    
    def test_generator_initialization(self, generator):
        """Test generator initializes with correct industries and use cases."""
        assert len(generator.INDUSTRIES) == 4
        assert "finance" in generator.INDUSTRIES
        assert "healthcare" in generator.INDUSTRIES
        assert "retail" in generator.INDUSTRIES
        assert "manufacturing" in generator.INDUSTRIES
        
        assert len(generator.USE_CASES) == 4
        assert "batch_processing" in generator.USE_CASES
        assert "real_time_streaming" in generator.USE_CASES
        assert "data_lake_ingestion" in generator.USE_CASES
        assert "consolidation" in generator.USE_CASES
    
    def test_generator_with_custom_analyzer(self, mock_analyzer):
        """Test generator initialization with custom analyzer."""
        generator = TemplateGenerator(analyzer=mock_analyzer)
        assert generator.analyzer is mock_analyzer
    
    def test_generate_examples_invalid_model(self, generator):
        """Test generate_examples raises error for non-Pydantic model."""
        class NotAModel:
            pass
        
        with pytest.raises(ValueError, match="is not a Pydantic model"):
            generator.generate_examples(NotAModel)
    
    def test_generate_examples_minimal_contract(self, generator):
        """Test generating examples for MinimalDataContract."""
        examples = generator.generate_examples(MinimalDataContract, count=2)
        
        assert len(examples) == 2
        
        for example in examples:
            # Validate structure
            assert "metadata" in example
            assert "ingestion" in example
            assert "additional_config" in example
            
            # Validate metadata
            metadata = example["metadata"]
            assert "id" in metadata
            assert "version" in metadata
            assert "owner" in metadata
            
            # Validate ingestion
            ingestion = example["ingestion"]
            assert "type" in ingestion
            assert "mode" in ingestion
            assert ingestion["type"] in [t.value for t in IngestionType]
            assert ingestion["mode"] in [m.value for m in IngestionMode]
            
            # Validate additional config
            additional = example["additional_config"]
            assert "industry" in additional
            assert "use_case" in additional
            assert "generated_at" in additional
    
    def test_generate_examples_with_specific_industries(self, generator):
        """Test generating examples for specific industries."""
        examples = generator.generate_examples(
            MinimalDataContract,
            count=2,
            industries=["finance", "healthcare"]
        )
        
        assert len(examples) == 2
        
        # Check that examples use specified industries
        industries_used = {ex["additional_config"]["industry"] for ex in examples}
        assert industries_used.issubset({"finance", "healthcare"})
    
    def test_generate_examples_with_specific_use_cases(self, generator):
        """Test generating examples for specific use cases."""
        examples = generator.generate_examples(
            MinimalDataContract,
            count=2,
            use_cases=["batch_processing", "real_time_streaming"]
        )
        
        assert len(examples) == 2
        
        # Check that examples use specified use cases
        use_cases_used = {ex["additional_config"]["use_case"] for ex in examples}
        assert use_cases_used.issubset({"batch_processing", "real_time_streaming"})
    
    def test_generate_examples_source_configuration(self, generator):
        """Test generating examples for SourceConfiguration."""
        examples = generator.generate_examples(SourceConfiguration, count=2)
        
        assert len(examples) == 2
        
        for example in examples:
            assert "type" in example
            assert "connection_params" in example
            assert example["type"] in [t.value for t in SourceType]
            assert isinstance(example["connection_params"], dict)
            assert len(example["connection_params"]) > 0
    
    def test_generate_examples_target_configuration(self, generator):
        """Test generating examples for TargetConfiguration."""
        examples = generator.generate_examples(TargetConfiguration, count=2)
        
        assert len(examples) == 2
        
        for example in examples:
            assert "type" in example
            assert "storage_layer" in example
            assert "path_pattern" in example
            assert "file_format" in example
            assert example["type"] in [t.value for t in TargetType]
            assert example["storage_layer"] in [l.value for l in StorageLayer]
            assert isinstance(example["path_pattern"], str)
            assert len(example["path_pattern"]) > 0
    
    def test_create_industry_variants(self, generator):
        """Test creating industry variants from base example."""
        base_example = {
            "metadata": {
                "id": "test_contract",
                "owner": "original_owner",
                "contact": "original@company.com",
                "tags": ["original"]
            },
            "path_pattern": "original/path"
        }
        
        variants = generator.create_industry_variants(
            base_example,
            ["finance", "healthcare"]
        )
        
        assert len(variants) == 2
        
        # Check that industry-specific adaptations were made
        for variant in variants:
            metadata = variant["metadata"]
            assert metadata["owner"] != "original_owner"
            assert metadata["contact"] != "original@company.com"
            assert metadata["tags"] != ["original"]
    
    def test_create_industry_variants_unknown_industry(self, generator):
        """Test creating variants with unknown industry logs warning."""
        base_example = {"metadata": {"id": "test"}}
        
        with patch('src.odcs_agent.templates.generator.logger') as mock_logger:
            variants = generator.create_industry_variants(
                base_example,
                ["unknown_industry"]
            )
            
            assert len(variants) == 0
            mock_logger.warning.assert_called_once()
    
    def test_serialize_examples_json_yaml(self, generator):
        """Test serializing examples to JSON and YAML formats."""
        examples = [
            {"id": "example1", "value": "test1"},
            {"id": "example2", "value": "test2"}
        ]
        
        with tempfile.TemporaryDirectory() as temp_dir:
            output_dir = Path(temp_dir)
            
            result = generator.serialize_examples(
                examples,
                output_dir,
                "TestModel",
                formats=["json", "yaml"]
            )
            
            # Check return structure
            assert "json" in result
            assert "yaml" in result
            assert len(result["json"]) == 2
            assert len(result["yaml"]) == 2
            
            # Check JSON files
            for json_file in result["json"]:
                assert json_file.exists()
                assert json_file.suffix == ".json"
                
                with open(json_file, 'r') as f:
                    data = json.load(f)
                    assert "id" in data
                    assert "value" in data
            
            # Check YAML files
            for yaml_file in result["yaml"]:
                assert yaml_file.exists()
                assert yaml_file.suffix == ".yaml"
                
                with open(yaml_file, 'r') as f:
                    data = yaml.safe_load(f)
                    assert "id" in data
                    assert "value" in data
    
    def test_serialize_examples_json_only(self, generator):
        """Test serializing examples to JSON format only."""
        examples = [{"id": "example1", "value": "test1"}]
        
        with tempfile.TemporaryDirectory() as temp_dir:
            output_dir = Path(temp_dir)
            
            result = generator.serialize_examples(
                examples,
                output_dir,
                "TestModel",
                formats=["json"]
            )
            
            assert "json" in result
            assert "yaml" not in result
            assert len(result["json"]) == 1
    
    def test_serialize_examples_creates_directory(self, generator):
        """Test that serialize_examples creates output directory if it doesn't exist."""
        examples = [{"id": "example1"}]
        
        with tempfile.TemporaryDirectory() as temp_dir:
            output_dir = Path(temp_dir) / "new_directory"
            assert not output_dir.exists()
            
            generator.serialize_examples(examples, output_dir, "TestModel")
            
            assert output_dir.exists()
            assert output_dir.is_dir()
    
    def test_generate_comprehensive_examples(self, generator):
        """Test generating comprehensive examples for multiple models."""
        with tempfile.TemporaryDirectory() as temp_dir:
            output_dir = Path(temp_dir)
            
            # Test with a subset of models to avoid long test times
            models = [MinimalDataContract, ContractMetadata]
            
            result = generator.generate_comprehensive_examples(
                output_dir,
                models=models
            )
            
            # Check results structure
            assert len(result) == 2
            assert "MinimalDataContract" in result
            assert "ContractMetadata" in result
            
            # Check that directories were created
            for model_name in result:
                model_dir = output_dir / model_name.lower()
                assert model_dir.exists()
                assert model_dir.is_dir()
                
                # Check that files were created
                model_result = result[model_name]
                assert "json" in model_result
                assert "yaml" in model_result
                assert len(model_result["json"]) > 0
                assert len(model_result["yaml"]) > 0
    
    def test_generate_comprehensive_examples_default_models(self, generator):
        """Test generating comprehensive examples with default models."""
        with tempfile.TemporaryDirectory() as temp_dir:
            output_dir = Path(temp_dir)
            
            # Mock the generation to avoid long test times
            with patch.object(generator, 'generate_examples') as mock_generate:
                mock_generate.return_value = [{"test": "example"}]
                
                with patch.object(generator, 'serialize_examples') as mock_serialize:
                    mock_serialize.return_value = {"json": [], "yaml": []}
                    
                    result = generator.generate_comprehensive_examples(output_dir)
                    
                    # Should call generate_examples for each default model
                    assert mock_generate.call_count == 8  # Number of default models
                    assert mock_serialize.call_count == 8
    
    def test_generate_source_params_sql_server(self, generator):
        """Test generating SQL Server source parameters."""
        industry_ctx = generator.INDUSTRIES["finance"]
        
        params = generator._generate_source_params(SourceType.SQL_SERVER, industry_ctx)
        
        assert "server" in params
        assert "database" in params
        assert "username" in params
        assert "password" in params
        assert "port" in params
        assert params["port"] == 1433
        assert "finance" in params["server"]
    
    def test_generate_source_params_api(self, generator):
        """Test generating API source parameters."""
        industry_ctx = generator.INDUSTRIES["retail"]
        
        params = generator._generate_source_params(SourceType.API, industry_ctx)
        
        assert "base_url" in params
        assert "api_key" in params
        assert "version" in params
        assert "timeout" in params
        assert "retail" in params["base_url"]
    
    def test_generate_target_params_aws_s3(self, generator):
        """Test generating AWS S3 target parameters."""
        industry_ctx = generator.INDUSTRIES["healthcare"]
        
        params = generator._generate_target_params(TargetType.AWS_S3, industry_ctx)
        
        assert "bucket" in params
        assert "region" in params
        assert "encryption" in params
        assert "healthcare" in params["bucket"]
    
    def test_generate_target_params_databricks(self, generator):
        """Test generating Databricks target parameters."""
        industry_ctx = generator.INDUSTRIES["manufacturing"]
        
        params = generator._generate_target_params(TargetType.DATABRICKS, industry_ctx)
        
        assert "workspace_url" in params
        assert "catalog" in params
        assert "schema" in params
        assert "manufacturing" in params["workspace_url"]
    
    def test_adapt_for_industry_updates_metadata(self, generator):
        """Test that industry adaptation updates metadata fields."""
        base_example = {
            "metadata": {
                "id": "test_contract",
                "owner": "original_owner",
                "contact": "original@company.com",
                "tags": ["original"]
            }
        }
        
        adapted = generator._adapt_for_industry(base_example, "finance")
        
        finance_ctx = generator.INDUSTRIES["finance"]
        metadata = adapted["metadata"]
        
        assert metadata["owner"] == finance_ctx.data_patterns["owner"]
        assert metadata["contact"] == finance_ctx.data_patterns["contact"]
        assert metadata["tags"] == finance_ctx.data_patterns["tags"]
    
    def test_adapt_for_industry_updates_path_pattern(self, generator):
        """Test that industry adaptation updates path patterns."""
        base_example = {
            "path_pattern": "original/path"
        }
        
        adapted = generator._adapt_for_industry(base_example, "healthcare")
        
        healthcare_ctx = generator.INDUSTRIES["healthcare"]
        expected_prefix = healthcare_ctx.data_patterns["path_prefix"]
        
        assert adapted["path_pattern"] == f"{expected_prefix}/data"
    
    def test_adapt_for_industry_preserves_other_fields(self, generator):
        """Test that industry adaptation preserves non-industry fields."""
        base_example = {
            "metadata": {
                "id": "test_contract",
                "version": "1.0.0",
                "owner": "original_owner"
            },
            "other_field": "should_be_preserved"
        }
        
        adapted = generator._adapt_for_industry(base_example, "finance")
        
        assert adapted["metadata"]["id"] == "test_contract"
        assert adapted["metadata"]["version"] == "1.0.0"
        assert adapted["other_field"] == "should_be_preserved"
    
    @patch('src.odcs_agent.templates.generator.logger')
    def test_generate_examples_handles_generation_errors(self, mock_logger, generator):
        """Test that generate_examples handles individual generation errors gracefully."""
        # Mock _generate_single_example to raise an error for some calls
        original_method = generator._generate_single_example
        
        def mock_generate_single_example(*args, **kwargs):
            if args[3] == 2:  # example_number == 2
                raise ValueError("Test error")
            return original_method(*args, **kwargs)
        
        with patch.object(generator, '_generate_single_example', side_effect=mock_generate_single_example):
            examples = generator.generate_examples(MinimalDataContract, count=3)
            
            # Should generate 2 examples (skipping the failed one)
            assert len(examples) == 2
            
            # Should log the warning
            mock_logger.warning.assert_called_once()
    
    @patch('src.odcs_agent.templates.generator.logger')
    def test_create_industry_variants_handles_adaptation_errors(self, mock_logger, generator):
        """Test that create_industry_variants handles adaptation errors gracefully."""
        base_example = {"metadata": {"id": "test"}}
        
        # Mock _adapt_for_industry to raise an error
        with patch.object(generator, '_adapt_for_industry', side_effect=ValueError("Test error")):
            variants = generator.create_industry_variants(base_example, ["finance"])
            
            assert len(variants) == 0
            mock_logger.warning.assert_called_once()
    
    @patch('src.odcs_agent.templates.generator.logger')
    def test_serialize_examples_handles_serialization_errors(self, mock_logger, generator):
        """Test that serialize_examples handles individual serialization errors gracefully."""
        examples = [
            {"id": "example1", "value": "test1"},
            {"id": "example2", "value": object()}  # Non-serializable object
        ]
        
        with tempfile.TemporaryDirectory() as temp_dir:
            output_dir = Path(temp_dir)
            
            result = generator.serialize_examples(examples, output_dir, "TestModel")
            
            # Should have fewer files due to serialization error
            total_files = sum(len(files) for files in result.values())
            assert total_files < len(examples) * 2  # 2 formats per example
            
            # Should log the error
            mock_logger.error.assert_called()