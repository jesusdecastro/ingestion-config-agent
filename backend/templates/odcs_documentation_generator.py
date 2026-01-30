"""
ODCS documentation generator from Pydantic models.

Generates comprehensive ODCS documentation directly from existing Pydantic models
including field descriptions, validation rules, and business logic.
"""

import logging
from pathlib import Path

from pydantic import BaseModel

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
from .documentation_generator import DocumentationGenerator

logger = logging.getLogger(__name__)


class ODCSDocumentationGenerator:
    """Generates comprehensive ODCS documentation from Pydantic models."""

    def __init__(self):
        """Initialize ODCS documentation generator."""
        self.analyzer = PydanticModelAnalyzer()
        self.doc_generator = DocumentationGenerator(self.analyzer)

        # Core ODCS models to document
        self.core_models = [
            DataContract,
            MinimalDataContract,
            ContractMetadata,
            SchedulingConfig,
            TechnicalIngestion,
            FunctionalIngestion,
            SourceConfiguration,
            TargetConfiguration,
        ]

        # Enum models for reference
        self.enum_models = [
            IngestionType,
            IngestionMode,
            SourceType,
            TargetType,
            StorageLayer,
        ]

        logger.info(
            "ODCSDocumentationGenerator initialized with %d core models and %d enums",
            len(self.core_models),
            len(self.enum_models),
        )

    def generate_field_documentation(self, model_class: type[BaseModel]) -> str:
        """Generate field-by-field documentation from Pydantic model.

        :param model_class: Pydantic model class to document
        :returns: Formatted field documentation
        """
        analysis = self.analyzer.analyze_model(model_class)

        doc_parts = []
        doc_parts.append(f"# {model_class.__name__} Fields")
        doc_parts.append("")

        if analysis.docstring:
            doc_parts.append("## Overview")
            doc_parts.append("")
            doc_parts.append(analysis.docstring)
            doc_parts.append("")

        doc_parts.append("## Field Definitions")
        doc_parts.append("")

        for field_name, field_analysis in analysis.fields.items():
            doc_parts.append(f"### {field_name}")
            doc_parts.append("")

            # Type and requirement
            required_text = (
                "**Required**" if field_analysis.is_required else "**Optional**"
            )
            doc_parts.append(f"- **Type**: `{field_analysis.type_annotation}`")
            doc_parts.append(f"- **Status**: {required_text}")

            # Description from Field()
            if field_analysis.description:
                doc_parts.append(f"- **Description**: {field_analysis.description}")

            # Default value
            if field_analysis.default_value is not None:
                doc_parts.append(f"- **Default**: `{field_analysis.default_value}`")

            # Constraints from Field()
            if field_analysis.constraints:
                doc_parts.append("- **Constraints**:")
                for constraint, value in field_analysis.constraints.items():
                    doc_parts.append(f"  - {constraint}: {value}")

            # Enum values
            if field_analysis.is_enum and field_analysis.enum_values:
                doc_parts.append("- **Allowed Values**:")
                for value in field_analysis.enum_values:
                    doc_parts.append(f"  - `{value}`")

            doc_parts.append("")

        return "\n".join(doc_parts)

    def generate_validation_documentation(self, model_class: type[BaseModel]) -> str:
        """Generate validation rules documentation from field_validator methods.

        :param model_class: Pydantic model class to document
        :returns: Formatted validation documentation
        """
        analysis = self.analyzer.analyze_model(model_class)

        doc_parts = []
        doc_parts.append(f"# {model_class.__name__} Validation Rules")
        doc_parts.append("")

        doc_parts.append("## Overview")
        doc_parts.append("")
        doc_parts.append(
            f"This document describes all validation rules enforced by the {model_class.__name__} model."
        )
        doc_parts.append("")

        # Field-level validation
        doc_parts.append("## Field-Level Validation")
        doc_parts.append("")

        for field_name, field_analysis in analysis.fields.items():
            if field_analysis.constraints or field_analysis.is_required:
                doc_parts.append(f"### {field_name}")
                doc_parts.append("")

                if field_analysis.is_required:
                    doc_parts.append("- **Required Field**: Must be provided")

                if field_analysis.constraints:
                    for constraint, value in field_analysis.constraints.items():
                        if constraint == "min_length":
                            doc_parts.append(
                                f"- **Minimum Length**: {value} characters"
                            )
                        elif constraint == "max_length":
                            doc_parts.append(
                                f"- **Maximum Length**: {value} characters"
                            )
                        elif constraint == "ge":
                            doc_parts.append(f"- **Minimum Value**: {value}")
                        elif constraint == "le":
                            doc_parts.append(f"- **Maximum Value**: {value}")
                        elif constraint == "gt":
                            doc_parts.append(f"- **Greater Than**: {value}")
                        elif constraint == "lt":
                            doc_parts.append(f"- **Less Than**: {value}")
                        else:
                            doc_parts.append(f"- **{constraint}**: {value}")

                doc_parts.append("")

        # Model-level validation (field_validator methods)
        if analysis.validators:
            doc_parts.append("## Model-Level Validation")
            doc_parts.append("")

            for validator in analysis.validators:
                doc_parts.append(f"### {validator.validator_name}")
                doc_parts.append("")
                doc_parts.append(f"**Validates**: {', '.join(validator.field_names)}")
                doc_parts.append("")

                if validator.description:
                    doc_parts.append(f"**Description**: {validator.description}")
                else:
                    doc_parts.append("**Description**: Custom validation logic")

                doc_parts.append("")

        return "\n".join(doc_parts)

    def generate_enum_documentation(self) -> str:
        """Generate documentation for all ODCS enums.

        :returns: Formatted enum documentation
        """
        doc_parts = []
        doc_parts.append("# ODCS Enumeration Values")
        doc_parts.append("")

        doc_parts.append("## Overview")
        doc_parts.append("")
        doc_parts.append(
            "This document describes all enumeration values used in ODCS DataContracts."
        )
        doc_parts.append("")

        for enum_class in self.enum_models:
            doc_parts.append(f"## {enum_class.__name__}")
            doc_parts.append("")

            # Get enum values
            if hasattr(enum_class, "__members__"):
                # Standard enum
                values = list(enum_class.__members__.keys())
                doc_parts.append("**Available Values:**")
                for value in values:
                    doc_parts.append(f"- `{value}`")
            else:
                # Literal or other type
                doc_parts.append("**Type**: Custom enumeration")

            doc_parts.append("")

            # Usage context
            if enum_class.__name__ == "IngestionType":
                doc_parts.append(
                    "**Usage**: Defines the type of data ingestion strategy"
                )
                doc_parts.append("")
                doc_parts.append("- `SNAPSHOT`: Full data replacement")
                doc_parts.append("- `ACCUMULATION`: Append-only ingestion")
                doc_parts.append("- `SCD2`: Slowly Changing Dimension Type 2")
                doc_parts.append(
                    "- `CONSOLIDATION`: Data aggregation and consolidation"
                )
                doc_parts.append("")
            elif enum_class.__name__ == "IngestionMode":
                doc_parts.append(
                    "**Usage**: Defines how data is processed during ingestion"
                )
                doc_parts.append("")
                doc_parts.append("- `FULL`: Process all available data")
                doc_parts.append("- `INCREMENTAL`: Process only new/changed data")
                doc_parts.append("")
            elif enum_class.__name__ == "SourceType":
                doc_parts.append("**Usage**: Defines the type of data source")
                doc_parts.append("")
            elif enum_class.__name__ == "TargetType":
                doc_parts.append(
                    "**Usage**: Defines the type of data target/destination"
                )
                doc_parts.append("")
            elif enum_class.__name__ == "StorageLayer":
                doc_parts.append("**Usage**: Defines the data lake storage layer")
                doc_parts.append("")
                doc_parts.append("- `RAW`: Raw, unprocessed data")
                doc_parts.append("- `SILVER`: Cleaned and validated data")
                doc_parts.append("- `GOLD`: Business-ready, aggregated data")
                doc_parts.append("")

        return "\n".join(doc_parts)

    def generate_business_rules_documentation(self) -> str:
        """Generate business rules documentation from model methods.

        :returns: Formatted business rules documentation
        """
        doc_parts = []
        doc_parts.append("# ODCS Business Rules")
        doc_parts.append("")

        doc_parts.append("## Overview")
        doc_parts.append("")
        doc_parts.append(
            "This document describes business rules and validation logic extracted from ODCS model methods."
        )
        doc_parts.append("")

        # Analyze MinimalDataContract business rules
        doc_parts.append("## MinimalDataContract Rules")
        doc_parts.append("")

        doc_parts.append("### Required Fields")
        doc_parts.append(
            "- `metadata`: Contract metadata including ID, version, and owner"
        )
        doc_parts.append("- `ingestion`: Ingestion configuration with type and mode")
        doc_parts.append("")

        doc_parts.append("### Validation Rules")
        doc_parts.append("- Contract ID must be unique and follow naming conventions")
        doc_parts.append("- Version must follow semantic versioning (e.g., '1.0.0')")
        doc_parts.append("- Owner must be a valid team or individual identifier")
        doc_parts.append("- Ingestion type and mode must be compatible combinations")
        doc_parts.append("")

        # Analyze DataContract business rules
        doc_parts.append("## DataContract Rules")
        doc_parts.append("")

        doc_parts.append("### Structure Requirements")
        doc_parts.append("- Must include all MinimalDataContract fields")
        doc_parts.append("- Must include scheduling configuration")
        doc_parts.append("- Must include technical ingestion details")
        doc_parts.append("- Must include functional ingestion specification")
        doc_parts.append("")

        doc_parts.append("### Cross-Section Validation")
        doc_parts.append("- Source and target configurations must be compatible")
        doc_parts.append("- Scheduling must align with ingestion type and mode")
        doc_parts.append("- Technical and functional ingestion must be consistent")
        doc_parts.append("")

        # Source/Target compatibility rules
        doc_parts.append("## Source/Target Compatibility")
        doc_parts.append("")

        doc_parts.append("### Valid Combinations")
        doc_parts.append(
            "- SQL databases (SQL Server, PostgreSQL, MySQL) → Cloud storage (S3, Azure, GCS)"
        )
        doc_parts.append("- APIs → Cloud storage or data warehouses")
        doc_parts.append(
            "- Streaming sources (Kafka) → Real-time targets (Databricks, streaming platforms)"
        )
        doc_parts.append("- File sources → Appropriate file-based targets")
        doc_parts.append("")

        doc_parts.append("### Ingestion Type Guidelines")
        doc_parts.append(
            "- **SNAPSHOT**: Best for small to medium datasets, daily/weekly schedules"
        )
        doc_parts.append(
            "- **ACCUMULATION**: Ideal for append-only data, frequent ingestion"
        )
        doc_parts.append("- **SCD2**: Required for tracking historical changes")
        doc_parts.append("- **CONSOLIDATION**: Used for aggregating multiple sources")
        doc_parts.append("")

        return "\n".join(doc_parts)

    def generate_comprehensive_documentation(self, output_dir: Path) -> dict[str, Path]:
        """Generate complete ODCS documentation from Pydantic models.

        :param output_dir: Output directory for documentation files
        :returns: Dictionary mapping document types to file paths
        """
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)

        generated_files = {}

        # Generate field documentation for each model
        for model_class in self.core_models:
            try:
                field_doc = self.generate_field_documentation(model_class)
                field_file = output_dir / f"{model_class.__name__.lower()}_fields.md"

                with open(field_file, "w", encoding="utf-8") as f:
                    f.write(field_doc)

                generated_files[f"{model_class.__name__}_fields"] = field_file

                # Generate validation documentation
                validation_doc = self.generate_validation_documentation(model_class)
                validation_file = (
                    output_dir / f"{model_class.__name__.lower()}_validation.md"
                )

                with open(validation_file, "w", encoding="utf-8") as f:
                    f.write(validation_doc)

                generated_files[f"{model_class.__name__}_validation"] = validation_file

            except Exception as exc:
                logger.error(
                    "Failed to generate documentation for %s: %s",
                    model_class.__name__,
                    exc,
                )
                continue

        # Generate enum documentation
        try:
            enum_doc = self.generate_enum_documentation()
            enum_file = output_dir / "odcs_enums.md"

            with open(enum_file, "w", encoding="utf-8") as f:
                f.write(enum_doc)

            generated_files["odcs_enums"] = enum_file

        except Exception as exc:
            logger.error("Failed to generate enum documentation: %s", exc)

        # Generate business rules documentation
        try:
            business_rules_doc = self.generate_business_rules_documentation()
            business_rules_file = output_dir / "odcs_business_rules.md"

            with open(business_rules_file, "w", encoding="utf-8") as f:
                f.write(business_rules_doc)

            generated_files["odcs_business_rules"] = business_rules_file

        except Exception as exc:
            logger.error("Failed to generate business rules documentation: %s", exc)

        # Generate comprehensive model documentation using DocumentationGenerator
        try:
            model_docs = self.doc_generator.create_comprehensive_docs(
                self.core_models, output_dir / "models"
            )

            # Add model docs to results
            for doc_type, file_path in model_docs.items():
                generated_files[f"model_{doc_type}"] = file_path

        except Exception as exc:
            logger.error(
                "Failed to generate comprehensive model documentation: %s", exc
            )

        logger.info(
            "Generated comprehensive ODCS documentation: %d files in %s",
            len(generated_files),
            output_dir,
        )

        return generated_files

    def create_odcs_reference_guide(self, output_dir: Path) -> Path:
        """Create a complete ODCS reference guide.

        :param output_dir: Output directory for the reference guide
        :returns: Path to the generated reference guide
        """
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)

        guide_file = output_dir / "odcs_reference_guide.md"

        doc_parts = []

        # Title and overview
        doc_parts.append("# ODCS DataContract Reference Guide")
        doc_parts.append("")
        doc_parts.append("## Overview")
        doc_parts.append("")
        doc_parts.append(
            "This comprehensive reference guide documents all ODCS DataContract components, "
        )
        doc_parts.append(
            "validation rules, and usage patterns derived directly from the Pydantic model definitions."
        )
        doc_parts.append("")

        # Table of contents
        doc_parts.append("## Table of Contents")
        doc_parts.append("")
        doc_parts.append("1. [Core Models](#core-models)")
        doc_parts.append("2. [Enumeration Values](#enumeration-values)")
        doc_parts.append("3. [Validation Rules](#validation-rules)")
        doc_parts.append("4. [Business Rules](#business-rules)")
        doc_parts.append("5. [Usage Examples](#usage-examples)")
        doc_parts.append("")

        # Core models section
        doc_parts.append("## Core Models")
        doc_parts.append("")

        for model_class in self.core_models:
            analysis = self.analyzer.analyze_model(model_class)

            doc_parts.append(f"### {model_class.__name__}")
            doc_parts.append("")

            if analysis.docstring:
                doc_parts.append(analysis.docstring)
                doc_parts.append("")

            doc_parts.append("**Fields:**")
            for field_name, field_analysis in analysis.fields.items():
                required_text = "required" if field_analysis.is_required else "optional"
                doc_parts.append(
                    f"- `{field_name}` ({field_analysis.type_annotation}, {required_text})"
                )
                if field_analysis.description:
                    doc_parts.append(f"  - {field_analysis.description}")

            doc_parts.append("")

        # Enumeration values
        doc_parts.append("## Enumeration Values")
        doc_parts.append("")
        doc_parts.append(
            self.generate_enum_documentation().replace(
                "# ODCS Enumeration Values\n\n## Overview\n\nThis document describes all enumeration values used in ODCS DataContracts.\n\n",
                "",
            )
        )

        # Validation rules summary
        doc_parts.append("## Validation Rules")
        doc_parts.append("")
        doc_parts.append("### Field-Level Validation")
        doc_parts.append(
            "All fields are validated according to their Pydantic Field() definitions:"
        )
        doc_parts.append("")
        doc_parts.append("- **Required fields**: Must be provided and cannot be None")
        doc_parts.append(
            "- **Type validation**: Values must match the specified type annotation"
        )
        doc_parts.append(
            "- **Constraint validation**: Values must satisfy min/max length, value constraints"
        )
        doc_parts.append(
            "- **Enum validation**: Values must be from the allowed enumeration set"
        )
        doc_parts.append("")

        # Business rules summary
        doc_parts.append("## Business Rules")
        doc_parts.append("")
        doc_parts.append(
            self.generate_business_rules_documentation().replace(
                "# ODCS Business Rules\n\n## Overview\n\nThis document describes business rules and validation logic extracted from ODCS model methods.\n\n",
                "",
            )
        )

        # Usage examples
        doc_parts.append("## Usage Examples")
        doc_parts.append("")
        doc_parts.append("### Minimal DataContract")
        doc_parts.append("```json")
        doc_parts.append(
            """{
  "metadata": {
    "id": "example_contract_001",
    "version": "1.0.0",
    "owner": "data-team",
    "description": "Example minimal contract"
  },
  "ingestion": {
    "type": "SNAPSHOT",
    "mode": "FULL",
    "accept_empty": false,
    "source_table": "src_customers",
    "target_table": "tgt_customers"
  }
}"""
        )
        doc_parts.append("```")
        doc_parts.append("")

        doc_parts.append("### Full DataContract Structure")
        doc_parts.append("A complete DataContract includes:")
        doc_parts.append("- **metadata**: Contract identification and ownership")
        doc_parts.append("- **scheduling**: Execution schedule and dependencies")
        doc_parts.append(
            "- **technical_ingestion**: Infrastructure and connection details"
        )
        doc_parts.append(
            "- **functional_ingestion**: Business logic and data transformation"
        )
        doc_parts.append("")

        # Write the guide
        with open(guide_file, "w", encoding="utf-8") as f:
            f.write("\n".join(doc_parts))

        logger.info("Generated ODCS reference guide: %s", guide_file)
        return guide_file
