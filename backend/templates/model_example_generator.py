"""
Model-driven example generator using Pydantic model factories.

Generates realistic ODCS examples using Pydantic model factories that respect
all field_validator constraints and create industry-specific variants.
"""

import json
import logging
import random
from pathlib import Path
from typing import Any

import yaml
from pydantic import BaseModel, ValidationError

from ..models.minimal_contract import MinimalDataContract
from ..models.odcs_models import (
    ContractMetadata,
    DataContract,
    FunctionalIngestion,
    IngestionMode,
    IngestionType,
    SchedulingConfig,
    TechnicalIngestion,
)
from ..models.source import SourceConfiguration, SourceType
from ..models.target import StorageLayer, TargetConfiguration, TargetType
from .analyzer import PydanticModelAnalyzer

logger = logging.getLogger(__name__)


class ModelExampleFactory:
    """Factory for generating realistic model examples."""

    def __init__(self):
        """Initialize model example factory."""
        self.analyzer = PydanticModelAnalyzer()

        # Industry-specific data patterns
        self.industry_patterns = {
            "finance": {
                "owner": "trading-team",
                "contact": "trading-support@company.com",
                "tags": ["trading", "risk", "compliance"],
                "tables": ["trades", "positions", "market_data", "customers"],
                "sources": [SourceType.SQL_SERVER, SourceType.API],
                "targets": [TargetType.AWS_S3, TargetType.DATABRICKS],
                "schedule": "0 2 * * *",  # Daily at 2 AM
            },
            "healthcare": {
                "owner": "healthcare-analytics",
                "contact": "health-data@company.com",
                "tags": ["healthcare", "patient-data", "hipaa"],
                "tables": ["patients", "treatments", "lab_results", "claims"],
                "sources": [SourceType.POSTGRESQL, SourceType.FILE],
                "targets": [TargetType.AZURE_DATA_LAKE, TargetType.AWS_S3],
                "schedule": "0 */6 * * *",  # Every 6 hours
            },
            "retail": {
                "owner": "retail-analytics",
                "contact": "retail-data@company.com",
                "tags": ["retail", "sales", "inventory"],
                "tables": ["orders", "customers", "products", "inventory"],
                "sources": [SourceType.MYSQL, SourceType.API],
                "targets": [TargetType.GCP_CLOUD_STORAGE, TargetType.DATABRICKS],
                "schedule": "0 */4 * * *",  # Every 4 hours
            },
            "manufacturing": {
                "owner": "manufacturing-ops",
                "contact": "ops-data@company.com",
                "tags": ["manufacturing", "iot", "quality"],
                "tables": ["sensor_data", "production_runs", "quality_metrics"],
                "sources": [SourceType.KAFKA, SourceType.POSTGRESQL],
                "targets": [TargetType.DATABRICKS, TargetType.AWS_S3],
                "schedule": "*/15 * * * *",  # Every 15 minutes
            },
        }

        # Use case patterns
        self.use_case_patterns = {
            "batch_processing": {
                "ingestion_type": IngestionType.SNAPSHOT,
                "ingestion_mode": IngestionMode.FULL,
                "description": "Daily batch processing of historical data",
            },
            "real_time_streaming": {
                "ingestion_type": IngestionType.ACCUMULATION,
                "ingestion_mode": IngestionMode.INCREMENTAL,
                "description": "Real-time streaming data ingestion",
            },
            "data_lake_ingestion": {
                "ingestion_type": IngestionType.SCD2,
                "ingestion_mode": IngestionMode.INCREMENTAL,
                "description": "Data lake ingestion with change tracking",
            },
            "consolidation": {
                "ingestion_type": IngestionType.CONSOLIDATION,
                "ingestion_mode": IngestionMode.FULL,
                "description": "Weekly data consolidation and aggregation",
            },
        }

        logger.info(
            "ModelExampleFactory initialized with %d industries and %d use cases",
            len(self.industry_patterns),
            len(self.use_case_patterns),
        )

    def create_valid_example(
        self,
        model_class: type[BaseModel],
        industry: str = "finance",
        use_case: str = "batch_processing",
    ) -> dict[str, Any]:
        """Create a valid example that passes all field_validator constraints.

        :param model_class: Pydantic model class to generate example for
        :param industry: Industry context for realistic data
        :param use_case: Use case context for appropriate configuration
        :returns: Valid example dictionary
        """
        if industry not in self.industry_patterns:
            industry = "finance"
        if use_case not in self.use_case_patterns:
            use_case = "batch_processing"

        industry_data = self.industry_patterns[industry]
        use_case_data = self.use_case_patterns[use_case]

        # Generate example based on model type
        if model_class == MinimalDataContract:
            return self._create_minimal_contract_example(industry_data, use_case_data)
        elif model_class == DataContract:
            return self._create_full_contract_example(industry_data, use_case_data)
        elif model_class == ContractMetadata:
            return self._create_metadata_example(industry_data, use_case_data)
        elif model_class == SchedulingConfig:
            return self._create_scheduling_example(industry_data, use_case_data)
        elif model_class == TechnicalIngestion:
            return self._create_technical_ingestion_example(
                industry_data, use_case_data
            )
        elif model_class == FunctionalIngestion:
            return self._create_functional_ingestion_example(
                industry_data, use_case_data
            )
        elif model_class == SourceConfiguration:
            return self._create_source_configuration_example(
                industry_data, use_case_data
            )
        elif model_class == TargetConfiguration:
            return self._create_target_configuration_example(
                industry_data, use_case_data
            )
        else:
            return self._create_generic_example(
                model_class, industry_data, use_case_data
            )

    def create_invalid_example(
        self, model_class: type[BaseModel], error_type: str = "missing_required"
    ) -> dict[str, Any]:
        """Create an invalid example that demonstrates validation errors.

        :param model_class: Pydantic model class to generate example for
        :param error_type: Type of validation error to demonstrate
        :returns: Invalid example dictionary
        """
        # Start with a valid example
        valid_example = self.create_valid_example(model_class)

        if error_type == "missing_required":
            # Remove a required field
            analysis = self.analyzer.analyze_model(model_class)
            required_fields = [
                name for name, field in analysis.fields.items() if field.is_required
            ]
            if required_fields:
                field_to_remove = random.choice(required_fields)
                valid_example.pop(field_to_remove, None)

        elif error_type == "invalid_type":
            # Change a field to wrong type
            analysis = self.analyzer.analyze_model(model_class)
            if analysis.fields:
                field_name = random.choice(list(analysis.fields.keys()))
                # Use a value that will definitely fail validation
                valid_example[field_name] = {"invalid": "object_instead_of_string"}

        elif error_type == "constraint_violation":
            # Violate field constraints
            analysis = self.analyzer.analyze_model(model_class)
            constraint_violated = False

            for field_name, field_analysis in analysis.fields.items():
                if field_analysis.constraints:
                    if (
                        "min_length" in field_analysis.constraints
                        and field_analysis.constraints["min_length"] > 1
                    ):
                        valid_example[field_name] = "x"  # Too short
                        constraint_violated = True
                        break
                    elif "max_length" in field_analysis.constraints:
                        valid_example[field_name] = "x" * (
                            field_analysis.constraints["max_length"] + 10
                        )  # Too long
                        constraint_violated = True
                        break
                    elif "ge" in field_analysis.constraints:
                        valid_example[field_name] = (
                            field_analysis.constraints["ge"] - 1
                        )  # Too small
                        constraint_violated = True
                        break
                    elif "le" in field_analysis.constraints:
                        valid_example[field_name] = (
                            field_analysis.constraints["le"] + 1
                        )  # Too large
                        constraint_violated = True
                        break

            # If no constraints found, create a generic constraint violation
            if not constraint_violated:
                # Try to find a string field and make it empty if it has min_length
                for field_name, field_analysis in analysis.fields.items():
                    if (
                        "str" in field_analysis.type_annotation
                        and field_analysis.is_required
                    ):
                        valid_example[field_name] = (
                            ""  # Empty string often violates constraints
                        )
                        break

        return valid_example

    def generate_industry_examples(
        self, model_class: type[BaseModel], industries: list[str] | None = None
    ) -> dict[str, dict[str, Any]]:
        """Generate examples for multiple industries.

        :param model_class: Pydantic model class to generate examples for
        :param industries: List of industries (default: all)
        :returns: Dictionary mapping industries to examples
        """
        if industries is None:
            industries = list(self.industry_patterns.keys())

        examples = {}

        for industry in industries:
            if industry in self.industry_patterns:
                try:
                    example = self.create_valid_example(model_class, industry)
                    examples[industry] = example
                except Exception as exc:
                    logger.warning(
                        "Failed to generate example for %s in %s: %s",
                        model_class.__name__,
                        industry,
                        exc,
                    )
                    continue

        return examples

    def generate_use_case_examples(
        self, model_class: type[BaseModel], use_cases: list[str] | None = None
    ) -> dict[str, dict[str, Any]]:
        """Generate examples for multiple use cases.

        :param model_class: Pydantic model class to generate examples for
        :param use_cases: List of use cases (default: all)
        :returns: Dictionary mapping use cases to examples
        """
        if use_cases is None:
            use_cases = list(self.use_case_patterns.keys())

        examples = {}

        for use_case in use_cases:
            if use_case in self.use_case_patterns:
                try:
                    example = self.create_valid_example(model_class, use_case=use_case)
                    examples[use_case] = example
                except Exception as exc:
                    logger.warning(
                        "Failed to generate example for %s in %s: %s",
                        model_class.__name__,
                        use_case,
                        exc,
                    )
                    continue

        return examples

    def validate_example(
        self, model_class: type[BaseModel], example: dict[str, Any]
    ) -> tuple[bool, list[str]]:
        """Validate an example against the model.

        :param model_class: Pydantic model class to validate against
        :param example: Example dictionary to validate
        :returns: Tuple of (is_valid, error_messages)
        """
        try:
            model_class.model_validate(example)
            return True, []
        except ValidationError as exc:
            error_messages = [str(error) for error in exc.errors()]
            return False, error_messages

    def generate_comprehensive_examples(
        self, output_dir: Path, models: list[type[BaseModel]] | None = None
    ) -> dict[str, dict[str, Path]]:
        """Generate comprehensive examples for all models and scenarios.

        :param output_dir: Output directory for example files
        :param models: List of models to generate examples for
        :returns: Dictionary mapping model names to generated files
        """
        if models is None:
            models = [
                MinimalDataContract,
                DataContract,
                ContractMetadata,
                SchedulingConfig,
                TechnicalIngestion,
                FunctionalIngestion,
                SourceConfiguration,
                TargetConfiguration,
            ]

        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)

        results = {}

        for model_class in models:
            model_name = model_class.__name__
            model_dir = output_dir / model_name.lower()
            model_dir.mkdir(exist_ok=True)

            model_results = {}

            try:
                # Generate industry examples
                industry_examples = self.generate_industry_examples(model_class)
                for industry, example in industry_examples.items():
                    # Validate example
                    is_valid, errors = self.validate_example(model_class, example)

                    if is_valid:
                        # Save as JSON
                        json_file = model_dir / f"{industry}_example.json"
                        with open(json_file, "w", encoding="utf-8") as f:
                            json.dump(example, f, indent=2, default=str)

                        # Save as YAML
                        yaml_file = model_dir / f"{industry}_example.yaml"
                        with open(yaml_file, "w", encoding="utf-8") as f:
                            yaml.dump(example, f, default_flow_style=False, indent=2)

                        model_results[f"{industry}_json"] = json_file
                        model_results[f"{industry}_yaml"] = yaml_file
                    else:
                        logger.warning(
                            "Generated invalid example for %s/%s: %s",
                            model_name,
                            industry,
                            errors,
                        )

                # Generate use case examples
                use_case_examples = self.generate_use_case_examples(model_class)
                for use_case, example in use_case_examples.items():
                    # Validate example
                    is_valid, errors = self.validate_example(model_class, example)

                    if is_valid:
                        # Save as JSON
                        json_file = model_dir / f"{use_case}_example.json"
                        with open(json_file, "w", encoding="utf-8") as f:
                            json.dump(example, f, indent=2, default=str)

                        model_results[f"{use_case}_json"] = json_file
                    else:
                        logger.warning(
                            "Generated invalid example for %s/%s: %s",
                            model_name,
                            use_case,
                            errors,
                        )

                # Generate invalid examples for common errors
                error_types = [
                    "missing_required",
                    "invalid_type",
                    "constraint_violation",
                ]
                for error_type in error_types:
                    try:
                        invalid_example = self.create_invalid_example(
                            model_class, error_type
                        )

                        # Verify it's actually invalid
                        is_valid, errors = self.validate_example(
                            model_class, invalid_example
                        )

                        if not is_valid:
                            # Save invalid example with error info
                            error_file = (
                                model_dir / f"invalid_{error_type}_example.json"
                            )
                            error_data = {
                                "example": invalid_example,
                                "expected_errors": errors,
                                "error_type": error_type,
                            }

                            with open(error_file, "w", encoding="utf-8") as f:
                                json.dump(error_data, f, indent=2, default=str)

                            model_results[f"invalid_{error_type}"] = error_file

                    except Exception as exc:
                        logger.warning(
                            "Failed to generate invalid example %s for %s: %s",
                            error_type,
                            model_name,
                            exc,
                        )
                        continue

                results[model_name] = model_results

            except Exception as exc:
                logger.error("Failed to generate examples for %s: %s", model_name, exc)
                continue

        logger.info(
            "Generated comprehensive examples for %d models in %s",
            len(results),
            output_dir,
        )

        return results

    def _create_minimal_contract_example(
        self, industry_data: dict[str, Any], use_case_data: dict[str, Any]
    ) -> dict[str, Any]:
        """Create MinimalDataContract example."""
        table_name = random.choice(industry_data["tables"])
        contract_id = f"{industry_data['owner'].replace('-', '_')}_{table_name}_{random.randint(1, 999):03d}"

        return {
            "metadata": {
                "id": contract_id,
                "version": "1.0.0",
                "owner": industry_data["owner"],
                "description": f"{use_case_data['description']} for {table_name} data",
            },
            "ingestion": {
                "type": use_case_data["ingestion_type"],
                "mode": use_case_data["ingestion_mode"],
                "accept_empty": random.choice([True, False]),
                "source_table": f"src_{table_name}",
                "target_table": f"tgt_{table_name}",
            },
        }

    def _create_full_contract_example(
        self, industry_data: dict[str, Any], use_case_data: dict[str, Any]
    ) -> dict[str, Any]:
        """Create full DataContract example."""
        return {
            "metadata": self._create_metadata_example(industry_data, use_case_data),
            "scheduling": self._create_scheduling_example(industry_data, use_case_data),
            "technical_ingestion": self._create_technical_ingestion_example(
                industry_data, use_case_data
            ),
            "functional_ingestion": self._create_functional_ingestion_example(
                industry_data, use_case_data
            ),
        }

    def _create_metadata_example(
        self, industry_data: dict[str, Any], use_case_data: dict[str, Any]
    ) -> dict[str, Any]:
        """Create ContractMetadata example."""
        table_name = random.choice(industry_data["tables"])
        contract_id = f"{industry_data['owner'].replace('-', '_')}_{table_name}_{random.randint(1, 999):03d}"

        return {
            "api_version": "v1",
            "kind": "DataContract",
            "id": contract_id,
            "version": f"1.{random.randint(0, 10)}.0",
            "status": "active",
            "description": f"{use_case_data['description']} for {table_name}",
            "tags": industry_data["tags"] + [table_name],
            "owner": industry_data["owner"],
            "contact": industry_data["contact"],
        }

    def _create_scheduling_example(
        self, industry_data: dict[str, Any], use_case_data: dict[str, Any]
    ) -> dict[str, Any]:
        """Create SchedulingConfig example."""
        return {
            "scheduler": "airflow",
            "schedule": {"cron": industry_data["schedule"], "timezone": "UTC"},
            "timeout": random.choice([3600, 7200, 10800]),
            "dependencies": {
                "upstream": [f"upstream_task_{i}" for i in range(random.randint(0, 2))],
                "downstream": [
                    f"downstream_task_{i}" for i in range(random.randint(0, 2))
                ],
            },
        }

    def _create_technical_ingestion_example(
        self, industry_data: dict[str, Any], use_case_data: dict[str, Any]
    ) -> dict[str, Any]:
        """Create TechnicalIngestion example."""
        source_type = random.choice(industry_data["sources"])
        target_type = random.choice(industry_data["targets"])

        return {
            "environment": {
                "compute": "databricks",
                "cluster_size": random.choice(["small", "medium", "large"]),
                "runtime": "11.3.x-scala2.12",
            },
            "source": self._create_source_params(source_type, industry_data),
            "target": self._create_target_params(target_type, industry_data),
        }

    def _create_functional_ingestion_example(
        self, industry_data: dict[str, Any], use_case_data: dict[str, Any]
    ) -> dict[str, Any]:
        """Create FunctionalIngestion example."""
        table_name = random.choice(industry_data["tables"])

        return {
            "environment": {
                "database": f"{industry_data['owner'].replace('-', '_')}_db",
                "schema": "raw",
            },
            "ingestion": {
                "type": use_case_data["ingestion_type"],
                "mode": use_case_data["ingestion_mode"],
                "batch_size": random.choice([1000, 5000, 10000]),
            },
            "source": {
                "table": f"src_{table_name}",
                "columns": ["id", "name", "created_at", "updated_at"],
                "filter": "active = 1",
            },
            "target": {
                "table": f"tgt_{table_name}",
                "partition_by": ["year", "month"],
                "format": "delta",
            },
        }

    def _create_source_configuration_example(
        self, industry_data: dict[str, Any], use_case_data: dict[str, Any]
    ) -> dict[str, Any]:
        """Create SourceConfiguration example."""
        source_type = random.choice(industry_data["sources"])
        table_name = random.choice(industry_data["tables"])

        return {
            "type": source_type,
            "connection_params": self._create_source_params(source_type, industry_data),
            "extraction_query": f"SELECT * FROM {table_name}",
            "incremental_column": (
                "updated_at"
                if use_case_data["ingestion_mode"] == IngestionMode.INCREMENTAL
                else None
            ),
        }

    def _create_target_configuration_example(
        self, industry_data: dict[str, Any], use_case_data: dict[str, Any]
    ) -> dict[str, Any]:
        """Create TargetConfiguration example."""
        target_type = random.choice(industry_data["targets"])
        table_name = random.choice(industry_data["tables"])

        return {
            "type": target_type,
            "storage_layer": random.choice(list(StorageLayer)),
            "path_pattern": f"{industry_data['owner']}/{table_name}",
            "partition_columns": (
                ["year", "month"] if random.choice([True, False]) else []
            ),
            "file_format": random.choice(["parquet", "delta", "json"]),
            "additional_config": self._create_target_params(target_type, industry_data),
        }

    def _create_source_params(
        self, source_type: SourceType, industry_data: dict[str, Any]
    ) -> dict[str, Any]:
        """Create source-specific connection parameters."""
        owner = industry_data["owner"].replace("-", "_")

        if source_type == SourceType.SQL_SERVER:
            return {
                "server": f"{owner}-sql-server.company.com",
                "database": f"{owner}_db",
                "username": "${sql_username}",
                "password": "${sql_password}",
                "port": 1433,
            }
        elif source_type == SourceType.POSTGRESQL:
            return {
                "host": f"{owner}-postgres.company.com",
                "database": f"{owner}_db",
                "username": "${pg_username}",
                "password": "${pg_password}",
                "port": 5432,
            }
        elif source_type == SourceType.API:
            return {
                "base_url": f"https://api.{owner}.company.com",
                "api_key": "${api_key}",
                "version": "v1",
                "timeout": 30,
            }
        elif source_type == SourceType.KAFKA:
            return {
                "bootstrap_servers": f"{owner}-kafka.company.com:9092",
                "topic": f"{owner}_events",
                "consumer_group": f"{owner}_consumer",
                "security_protocol": "SASL_SSL",
            }
        else:
            return {"path": f"/data/{owner}/raw/", "format": "csv", "delimiter": ","}

    def _create_target_params(
        self, target_type: TargetType, industry_data: dict[str, Any]
    ) -> dict[str, Any]:
        """Create target-specific configuration parameters."""
        owner = industry_data["owner"].replace("-", "_")

        if target_type == TargetType.AWS_S3:
            return {
                "bucket": f"{owner}-data-lake",
                "region": "us-east-1",
                "encryption": "AES256",
            }
        elif target_type == TargetType.AZURE_DATA_LAKE:
            return {
                "account_name": f"{owner}datalake",
                "container": "raw-data",
                "sas_token": "${azure_sas_token}",
            }
        elif target_type == TargetType.GCP_CLOUD_STORAGE:
            return {
                "bucket": f"{owner}-data-warehouse",
                "project_id": f"{owner}-analytics",
                "location": "us-central1",
            }
        elif target_type == TargetType.DATABRICKS:
            return {
                "workspace_url": f"https://{owner}.cloud.databricks.com",
                "catalog": f"{owner}_catalog",
                "schema": "raw",
            }
        else:
            return {}

    def _create_generic_example(
        self,
        model_class: type[BaseModel],
        industry_data: dict[str, Any],
        use_case_data: dict[str, Any],
    ) -> dict[str, Any]:
        """Create generic example for any Pydantic model."""
        analysis = self.analyzer.analyze_model(model_class)

        example = {}

        for field_name, field_analysis in analysis.fields.items():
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
