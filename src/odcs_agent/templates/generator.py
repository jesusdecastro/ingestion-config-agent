"""
Template generator for automatic ODCS example creation.

Generates realistic ODCS DataContract examples from Pydantic models with
industry-specific variants and use case adaptations.
"""

import json
import logging
import random
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Type
from uuid import uuid4

import yaml
from pydantic import BaseModel

from ..models.base import ODCSBaseModel
from ..models.minimal_contract import MinimalDataContract
from ..models.odcs_models import (
    DataContract,
    ContractMetadata,
    SchedulingConfig,
    TechnicalIngestion,
    FunctionalIngestion,
    IngestionType,
    IngestionMode,
)
from ..models.source import SourceConfiguration, SourceType
from ..models.target import TargetConfiguration, TargetType, StorageLayer
from .analyzer import PydanticModelAnalyzer, ModelAnalysis

logger = logging.getLogger(__name__)


class IndustryContext:
    """Industry-specific context for template generation."""
    
    def __init__(
        self,
        name: str,
        typical_sources: list[SourceType],
        typical_targets: list[TargetType],
        common_tables: list[str],
        data_patterns: dict[str, Any]
    ):
        self.name = name
        self.typical_sources = typical_sources
        self.typical_targets = typical_targets
        self.common_tables = common_tables
        self.data_patterns = data_patterns


class UseCaseContext:
    """Use case-specific context for template generation."""
    
    def __init__(
        self,
        name: str,
        preferred_ingestion_type: IngestionType,
        preferred_ingestion_mode: IngestionMode,
        typical_schedule: str,
        description: str
    ):
        self.name = name
        self.preferred_ingestion_type = preferred_ingestion_type
        self.preferred_ingestion_mode = preferred_ingestion_mode
        self.typical_schedule = typical_schedule
        self.description = description


class TemplateGenerator:
    """Generates realistic ODCS examples from Pydantic models."""
    
    # Industry contexts for realistic example generation
    INDUSTRIES = {
        "finance": IndustryContext(
            name="finance",
            typical_sources=[SourceType.SQL_SERVER, SourceType.API],
            typical_targets=[TargetType.AWS_S3, TargetType.DATABRICKS],
            common_tables=["trades", "positions", "market_data", "customers"],
            data_patterns={
                "owner": "trading-team",
                "contact": "trading-support@company.com",
                "tags": ["trading", "risk", "compliance"],
                "path_prefix": "finance/trading"
            }
        ),
        "healthcare": IndustryContext(
            name="healthcare",
            typical_sources=[SourceType.POSTGRESQL, SourceType.FILE],
            typical_targets=[TargetType.AZURE_DATA_LAKE, TargetType.AWS_S3],
            common_tables=["patients", "treatments", "lab_results", "claims"],
            data_patterns={
                "owner": "healthcare-analytics",
                "contact": "health-data@company.com",
                "tags": ["healthcare", "patient-data", "hipaa"],
                "path_prefix": "healthcare/clinical"
            }
        ),
        "retail": IndustryContext(
            name="retail",
            typical_sources=[SourceType.MYSQL, SourceType.API],
            typical_targets=[TargetType.GCP_CLOUD_STORAGE, TargetType.DATABRICKS],
            common_tables=["orders", "customers", "products", "inventory"],
            data_patterns={
                "owner": "retail-analytics",
                "contact": "retail-data@company.com",
                "tags": ["retail", "sales", "inventory"],
                "path_prefix": "retail/sales"
            }
        ),
        "manufacturing": IndustryContext(
            name="manufacturing",
            typical_sources=[SourceType.KAFKA, SourceType.POSTGRESQL],
            typical_targets=[TargetType.DATABRICKS, TargetType.AWS_S3],
            common_tables=["sensor_data", "production_runs", "quality_metrics"],
            data_patterns={
                "owner": "manufacturing-ops",
                "contact": "ops-data@company.com",
                "tags": ["manufacturing", "iot", "quality"],
                "path_prefix": "manufacturing/production"
            }
        )
    }
    
    # Use case contexts for realistic scenarios
    USE_CASES = {
        "batch_processing": UseCaseContext(
            name="batch_processing",
            preferred_ingestion_type=IngestionType.SNAPSHOT,
            preferred_ingestion_mode=IngestionMode.FULL,
            typical_schedule="0 2 * * *",  # Daily at 2 AM
            description="Daily batch processing of historical data"
        ),
        "real_time_streaming": UseCaseContext(
            name="real_time_streaming",
            preferred_ingestion_type=IngestionType.ACCUMULATION,
            preferred_ingestion_mode=IngestionMode.INCREMENTAL,
            typical_schedule="*/15 * * * *",  # Every 15 minutes
            description="Real-time streaming data ingestion"
        ),
        "data_lake_ingestion": UseCaseContext(
            name="data_lake_ingestion",
            preferred_ingestion_type=IngestionType.SCD2,
            preferred_ingestion_mode=IngestionMode.INCREMENTAL,
            typical_schedule="0 */4 * * *",  # Every 4 hours
            description="Data lake ingestion with change tracking"
        ),
        "consolidation": UseCaseContext(
            name="consolidation",
            preferred_ingestion_type=IngestionType.CONSOLIDATION,
            preferred_ingestion_mode=IngestionMode.FULL,
            typical_schedule="0 6 * * 0",  # Weekly on Sunday at 6 AM
            description="Weekly data consolidation and aggregation"
        )
    }
    
    def __init__(self, analyzer: PydanticModelAnalyzer | None = None):
        """Initialize template generator.
        
        :param analyzer: Model analyzer instance for introspection
        """
        self.analyzer = analyzer or PydanticModelAnalyzer()
        
        logger.info("TemplateGenerator initialized with %d industries and %d use cases",
                   len(self.INDUSTRIES), len(self.USE_CASES))
    
    def generate_examples(
        self,
        model_class: Type[BaseModel],
        count: int = 5,
        industries: list[str] | None = None,
        use_cases: list[str] | None = None
    ) -> list[dict[str, Any]]:
        """Create varied, realistic examples for different scenarios.
        
        :param model_class: Pydantic model class to generate examples for
        :param count: Number of examples to generate
        :param industries: Specific industries to target (default: all)
        :param use_cases: Specific use cases to target (default: all)
        :returns: List of generated example dictionaries
        """
        if not issubclass(model_class, BaseModel):
            raise ValueError(f"{model_class.__name__} is not a Pydantic model")
        
        # Default to all industries and use cases
        target_industries = industries or list(self.INDUSTRIES.keys())
        target_use_cases = use_cases or list(self.USE_CASES.keys())
        
        examples = []
        model_name = model_class.__name__
        
        logger.info("Generating %d examples for %s across %d industries and %d use cases",
                   count, model_name, len(target_industries), len(target_use_cases))
        
        for i in range(count):
            # Cycle through industries and use cases
            industry = target_industries[i % len(target_industries)]
            use_case = target_use_cases[i % len(target_use_cases)]
            
            try:
                example = self._generate_single_example(
                    model_class, industry, use_case, i + 1
                )
                examples.append(example)
                
            except Exception as exc:
                logger.warning("Failed to generate example %d for %s: %s",
                             i + 1, model_name, exc)
                continue
        
        logger.info("Successfully generated %d examples for %s", len(examples), model_name)
        return examples
    
    def create_industry_variants(
        self,
        base_example: dict[str, Any],
        industries: list[str]
    ) -> list[dict[str, Any]]:
        """Adapt examples for different industry contexts.
        
        :param base_example: Base example to adapt
        :param industries: List of target industries
        :returns: List of industry-adapted examples
        """
        variants = []
        
        for industry in industries:
            if industry not in self.INDUSTRIES:
                logger.warning("Unknown industry: %s", industry)
                continue
            
            try:
                variant = self._adapt_for_industry(base_example, industry)
                variants.append(variant)
                
            except Exception as exc:
                logger.warning("Failed to create variant for industry %s: %s",
                             industry, exc)
                continue
        
        logger.info("Created %d industry variants", len(variants))
        return variants
    
    def serialize_examples(
        self,
        examples: list[dict[str, Any]],
        output_dir: Path,
        model_name: str,
        formats: list[str] | None = None
    ) -> dict[str, list[Path]]:
        """Serialize examples to JSON and YAML formats.
        
        :param examples: List of examples to serialize
        :param output_dir: Output directory for serialized files
        :param model_name: Name of the model for file naming
        :param formats: Output formats (default: ['json', 'yaml'])
        :returns: Dictionary mapping formats to file paths
        """
        formats = formats or ['json', 'yaml']
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)
        
        serialized_files = {fmt: [] for fmt in formats}
        
        for i, example in enumerate(examples, 1):
            base_filename = f"{model_name.lower()}_example_{i:03d}"
            
            for fmt in formats:
                try:
                    if fmt == 'json':
                        file_path = output_dir / f"{base_filename}.json"
                        with open(file_path, 'w', encoding='utf-8') as f:
                            json.dump(example, f, indent=2, default=str)
                        serialized_files['json'].append(file_path)
                        
                    elif fmt == 'yaml':
                        file_path = output_dir / f"{base_filename}.yaml"
                        with open(file_path, 'w', encoding='utf-8') as f:
                            yaml.dump(example, f, default_flow_style=False, indent=2)
                        serialized_files['yaml'].append(file_path)
                        
                except Exception as exc:
                    logger.error("Failed to serialize example %d as %s: %s",
                               i, fmt, exc)
                    continue
        
        total_files = sum(len(files) for files in serialized_files.values())
        logger.info("Serialized %d examples to %d files in %s",
                   len(examples), total_files, output_dir)
        
        return serialized_files
    
    def generate_comprehensive_examples(
        self,
        output_dir: Path,
        models: list[Type[BaseModel]] | None = None
    ) -> dict[str, dict[str, list[Path]]]:
        """Generate comprehensive examples for all ODCS models.
        
        :param output_dir: Base output directory
        :param models: Specific models to generate for (default: all ODCS models)
        :returns: Dictionary mapping model names to serialized file paths
        """
        # Default to main ODCS models
        if models is None:
            models = [
                MinimalDataContract,
                DataContract,
                ContractMetadata,
                SchedulingConfig,
                TechnicalIngestion,
                FunctionalIngestion,
                SourceConfiguration,
                TargetConfiguration
            ]
        
        results = {}
        
        for model_class in models:
            model_name = model_class.__name__
            logger.info("Generating comprehensive examples for %s", model_name)
            
            try:
                # Generate examples
                examples = self.generate_examples(model_class, count=8)
                
                # Create model-specific output directory
                model_output_dir = output_dir / model_name.lower()
                
                # Serialize examples
                serialized_files = self.serialize_examples(
                    examples, model_output_dir, model_name
                )
                
                results[model_name] = serialized_files
                
            except Exception as exc:
                logger.error("Failed to generate examples for %s: %s",
                           model_name, exc)
                continue
        
        logger.info("Generated comprehensive examples for %d models", len(results))
        return results
    
    def _generate_single_example(
        self,
        model_class: Type[BaseModel],
        industry: str,
        use_case: str,
        example_number: int
    ) -> dict[str, Any]:
        """Generate a single example for specific industry and use case.
        
        :param model_class: Model class to generate example for
        :param industry: Target industry context
        :param use_case: Target use case context
        :param example_number: Sequential example number
        :returns: Generated example dictionary
        """
        industry_ctx = self.INDUSTRIES[industry]
        use_case_ctx = self.USE_CASES[use_case]
        
        # Generate based on model type
        if model_class == MinimalDataContract:
            return self._generate_minimal_contract(industry_ctx, use_case_ctx, example_number)
        elif model_class == DataContract:
            return self._generate_full_contract(industry_ctx, use_case_ctx, example_number)
        elif model_class == ContractMetadata:
            return self._generate_metadata(industry_ctx, use_case_ctx, example_number)
        elif model_class == SourceConfiguration:
            return self._generate_source_config(industry_ctx, use_case_ctx, example_number)
        elif model_class == TargetConfiguration:
            return self._generate_target_config(industry_ctx, use_case_ctx, example_number)
        else:
            # Generic generation for other models
            return self._generate_generic_example(model_class, industry_ctx, use_case_ctx)
    
    def _generate_minimal_contract(
        self,
        industry_ctx: IndustryContext,
        use_case_ctx: UseCaseContext,
        example_number: int
    ) -> dict[str, Any]:
        """Generate MinimalDataContract example."""
        table_name = random.choice(industry_ctx.common_tables)
        contract_id = f"{industry_ctx.name}_{table_name}_{example_number:03d}"
        
        return {
            "metadata": {
                "id": contract_id,
                "version": "1.0.0",
                "owner": industry_ctx.data_patterns["owner"],
                "description": f"{use_case_ctx.description} for {table_name} data"
            },
            "ingestion": {
                "type": use_case_ctx.preferred_ingestion_type.value,
                "mode": use_case_ctx.preferred_ingestion_mode.value,
                "accept_empty": random.choice([True, False]),
                "source_table": f"src_{table_name}",
                "target_table": f"tgt_{table_name}"
            },
            "additional_config": {
                "industry": industry_ctx.name,
                "use_case": use_case_ctx.name,
                "generated_at": datetime.now().isoformat()
            }
        }
    
    def _generate_full_contract(
        self,
        industry_ctx: IndustryContext,
        use_case_ctx: UseCaseContext,
        example_number: int
    ) -> dict[str, Any]:
        """Generate full DataContract example."""
        table_name = random.choice(industry_ctx.common_tables)
        contract_id = f"{industry_ctx.name}_{table_name}_{example_number:03d}"
        
        return {
            "metadata": self._generate_metadata(industry_ctx, use_case_ctx, example_number),
            "scheduling": self._generate_scheduling(industry_ctx, use_case_ctx, example_number),
            "technical_ingestion": self._generate_technical_ingestion(
                industry_ctx, use_case_ctx, example_number
            ),
            "functional_ingestion": self._generate_functional_ingestion(
                industry_ctx, use_case_ctx, example_number
            )
        }
    
    def _generate_metadata(
        self,
        industry_ctx: IndustryContext,
        use_case_ctx: UseCaseContext,
        example_number: int
    ) -> dict[str, Any]:
        """Generate ContractMetadata example."""
        table_name = random.choice(industry_ctx.common_tables)
        contract_id = f"{industry_ctx.name}_{table_name}_{example_number:03d}"
        
        return {
            "api_version": "v1",
            "kind": "DataContract",
            "id": contract_id,
            "version": f"1.{example_number}.0",
            "status": "active",
            "description": f"{use_case_ctx.description} for {table_name} in {industry_ctx.name}",
            "tags": industry_ctx.data_patterns["tags"] + [use_case_ctx.name],
            "owner": industry_ctx.data_patterns["owner"],
            "contact": industry_ctx.data_patterns["contact"]
        }
    
    def _generate_scheduling(
        self,
        industry_ctx: IndustryContext,
        use_case_ctx: UseCaseContext,
        example_number: int
    ) -> dict[str, Any]:
        """Generate SchedulingConfig example."""
        return {
            "scheduler": "airflow",
            "schedule": {
                "cron": use_case_ctx.typical_schedule,
                "timezone": "UTC"
            },
            "timeout": random.choice([3600, 7200, 10800]),  # 1-3 hours
            "dependencies": {
                "upstream": [f"upstream_task_{i}" for i in range(random.randint(0, 3))],
                "downstream": [f"downstream_task_{i}" for i in range(random.randint(0, 2))]
            },
            "execution_window": {
                "start": "02:00",
                "end": "06:00"
            }
        }
    
    def _generate_technical_ingestion(
        self,
        industry_ctx: IndustryContext,
        use_case_ctx: UseCaseContext,
        example_number: int
    ) -> dict[str, Any]:
        """Generate TechnicalIngestion example."""
        source_type = random.choice(industry_ctx.typical_sources)
        target_type = random.choice(industry_ctx.typical_targets)
        
        return {
            "environment": {
                "compute": "databricks",
                "cluster_size": random.choice(["small", "medium", "large"]),
                "runtime": "11.3.x-scala2.12"
            },
            "source": self._generate_source_params(source_type, industry_ctx),
            "target": self._generate_target_params(target_type, industry_ctx)
        }
    
    def _generate_functional_ingestion(
        self,
        industry_ctx: IndustryContext,
        use_case_ctx: UseCaseContext,
        example_number: int
    ) -> dict[str, Any]:
        """Generate FunctionalIngestion example."""
        table_name = random.choice(industry_ctx.common_tables)
        
        return {
            "environment": {
                "database": f"{industry_ctx.name}_db",
                "schema": "raw"
            },
            "ingestion": {
                "type": use_case_ctx.preferred_ingestion_type.value,
                "mode": use_case_ctx.preferred_ingestion_mode.value,
                "batch_size": random.choice([1000, 5000, 10000])
            },
            "source": {
                "table": f"src_{table_name}",
                "columns": ["id", "name", "created_at", "updated_at"],
                "filter": "active = 1"
            },
            "target": {
                "table": f"tgt_{table_name}",
                "partition_by": ["year", "month"],
                "format": "delta"
            }
        }
    
    def _generate_source_config(
        self,
        industry_ctx: IndustryContext,
        use_case_ctx: UseCaseContext,
        example_number: int
    ) -> dict[str, Any]:
        """Generate SourceConfiguration example."""
        source_type = random.choice(industry_ctx.typical_sources)
        
        return {
            "type": source_type.value,
            "connection_params": self._generate_source_params(source_type, industry_ctx),
            "extraction_query": f"SELECT * FROM {random.choice(industry_ctx.common_tables)}",
            "incremental_column": "updated_at" if use_case_ctx.preferred_ingestion_mode == IngestionMode.INCREMENTAL else None
        }
    
    def _generate_target_config(
        self,
        industry_ctx: IndustryContext,
        use_case_ctx: UseCaseContext,
        example_number: int
    ) -> dict[str, Any]:
        """Generate TargetConfiguration example."""
        target_type = random.choice(industry_ctx.typical_targets)
        table_name = random.choice(industry_ctx.common_tables)
        
        return {
            "type": target_type.value,
            "storage_layer": random.choice(list(StorageLayer)).value,
            "path_pattern": f"{industry_ctx.data_patterns['path_prefix']}/{table_name}",
            "partition_columns": ["year", "month"] if random.choice([True, False]) else [],
            "file_format": random.choice(["parquet", "delta", "json"]),
            "additional_config": self._generate_target_params(target_type, industry_ctx)
        }
    
    def _generate_source_params(
        self,
        source_type: SourceType,
        industry_ctx: IndustryContext
    ) -> dict[str, Any]:
        """Generate source-specific connection parameters."""
        if source_type == SourceType.SQL_SERVER:
            return {
                "server": f"{industry_ctx.name}-sql-server.company.com",
                "database": f"{industry_ctx.name}_db",
                "username": "${sql_username}",
                "password": "${sql_password}",
                "port": 1433
            }
        elif source_type == SourceType.POSTGRESQL:
            return {
                "host": f"{industry_ctx.name}-postgres.company.com",
                "database": f"{industry_ctx.name}_db",
                "username": "${pg_username}",
                "password": "${pg_password}",
                "port": 5432
            }
        elif source_type == SourceType.API:
            return {
                "base_url": f"https://api.{industry_ctx.name}.company.com",
                "api_key": "${api_key}",
                "version": "v1",
                "timeout": 30
            }
        elif source_type == SourceType.KAFKA:
            return {
                "bootstrap_servers": f"{industry_ctx.name}-kafka.company.com:9092",
                "topic": f"{industry_ctx.name}_events",
                "consumer_group": f"{industry_ctx.name}_consumer",
                "security_protocol": "SASL_SSL"
            }
        else:
            return {
                "path": f"/data/{industry_ctx.name}/raw/",
                "format": "csv",
                "delimiter": ","
            }
    
    def _generate_target_params(
        self,
        target_type: TargetType,
        industry_ctx: IndustryContext
    ) -> dict[str, Any]:
        """Generate target-specific configuration parameters."""
        if target_type == TargetType.AWS_S3:
            return {
                "bucket": f"{industry_ctx.name}-data-lake",
                "region": "us-east-1",
                "encryption": "AES256"
            }
        elif target_type == TargetType.AZURE_DATA_LAKE:
            return {
                "account_name": f"{industry_ctx.name}datalake",
                "container": "raw-data",
                "sas_token": "${azure_sas_token}"
            }
        elif target_type == TargetType.GCP_CLOUD_STORAGE:
            return {
                "bucket": f"{industry_ctx.name}-data-warehouse",
                "project_id": f"{industry_ctx.name}-analytics",
                "location": "us-central1"
            }
        elif target_type == TargetType.DATABRICKS:
            return {
                "workspace_url": f"https://{industry_ctx.name}.cloud.databricks.com",
                "catalog": f"{industry_ctx.name}_catalog",
                "schema": "raw"
            }
        else:
            return {}
    
    def _generate_generic_example(
        self,
        model_class: Type[BaseModel],
        industry_ctx: IndustryContext,
        use_case_ctx: UseCaseContext
    ) -> dict[str, Any]:
        """Generate generic example for any Pydantic model."""
        # Analyze the model to understand its structure
        analysis = self.analyzer.analyze_model(model_class)
        
        example = {}
        
        for field_name, field_analysis in analysis.fields.items():
            # Generate appropriate values based on field type and constraints
            if field_analysis.is_enum and field_analysis.enum_values:
                example[field_name] = random.choice(field_analysis.enum_values)
            elif "str" in field_analysis.type_annotation:
                example[field_name] = f"example_{field_name}_{random.randint(1, 100)}"
            elif "int" in field_analysis.type_annotation:
                example[field_name] = random.randint(1, 1000)
            elif "bool" in field_analysis.type_annotation:
                example[field_name] = random.choice([True, False])
            elif "list" in field_analysis.type_annotation:
                example[field_name] = [f"item_{i}" for i in range(random.randint(1, 3))]
            elif "dict" in field_analysis.type_annotation:
                example[field_name] = {"key": "value", "example": True}
            elif not field_analysis.is_required:
                # Optional field - sometimes include, sometimes don't
                if random.choice([True, False]):
                    example[field_name] = None
        
        return example
    
    def _adapt_for_industry(
        self,
        base_example: dict[str, Any],
        industry: str
    ) -> dict[str, Any]:
        """Adapt base example for specific industry context."""
        industry_ctx = self.INDUSTRIES[industry]
        adapted = base_example.copy()
        
        # Update industry-specific fields if they exist
        if "metadata" in adapted and isinstance(adapted["metadata"], dict):
            metadata = adapted["metadata"]
            if "owner" in metadata:
                metadata["owner"] = industry_ctx.data_patterns["owner"]
            if "contact" in metadata:
                metadata["contact"] = industry_ctx.data_patterns["contact"]
            if "tags" in metadata:
                metadata["tags"] = industry_ctx.data_patterns["tags"]
        
        # Update path patterns if they exist
        if "path_pattern" in adapted:
            adapted["path_pattern"] = f"{industry_ctx.data_patterns['path_prefix']}/data"
        
        return adapted