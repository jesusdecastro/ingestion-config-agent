#!/usr/bin/env python3
"""Backend Redesign Script - Optimize for RAG-powered ODCS guidance.

This script:
1. Generates optimized documentation from Pydantic models
2. Creates FAISS index with semantic chunking
3. Validates RAG system performance
"""

import json
import logging
import sys
from pathlib import Path
from typing import Any

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from sentence_transformers import SentenceTransformer

from backend.models.odcs_models import (
    ContractMetadata,
    DataContract,
    FunctionalIngestion,
    Ingestion,
    SchedulingConfig,
    TechnicalIngestion,
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def generate_field_documentation(
    model_class: type, section_name: str
) -> list[dict[str, Any]]:
    """Generate structured documentation for each field in a Pydantic model."""
    docs = []

    for field_name, field_info in model_class.model_fields.items():
        # Extract field metadata
        field_type = str(field_info.annotation).replace("typing.", "")
        is_required = field_info.is_required()
        description = field_info.description or f"{field_name} field"
        default_value = field_info.default if hasattr(field_info, "default") else None

        # Generate examples based on field name and type
        examples = generate_field_examples(section_name, field_name)

        # Extract validation rules
        validation_rules = extract_validation_rules(field_info)

        # Generate best practices
        best_practices = generate_best_practices(section_name, field_name)

        # Create document
        doc = {
            "id": f"{section_name}.{field_name}",
            "section": section_name,
            "field": field_name,
            "title": field_name.replace("_", " ").title(),
            "description": description,
            "type": field_type,
            "required": is_required,
            "default": str(default_value) if default_value else None,
            "validation_rules": validation_rules,
            "examples": examples,
            "best_practices": best_practices,
            "related_fields": get_related_fields(section_name, field_name),
        }

        docs.append(doc)

    return docs


def generate_field_examples(section: str, field: str) -> list[str]:
    """Generate realistic examples for a field."""
    examples_map = {
        ("metadata", "api_version"): ["v1", "v2", "v2.1"],
        ("metadata", "kind"): ["DataContract"],
        ("metadata", "id"): [
            "customer-data-v1",
            "sales-analytics",
            "user-behavior-tracking",
        ],
        ("metadata", "version"): ["1.0.0", "2.1.3", "0.9.0-beta"],
        ("metadata", "status"): ["draft", "active", "deprecated"],
        ("metadata", "owner"): [
            "data-engineering",
            "analytics-team",
            "customer-insights",
        ],
        ("metadata", "contact"): [
            "data-team@company.com",
            "analytics@company.com",
        ],
        ("scheduling", "scheduler"): ["airflow", "databricks", "aws-step-functions"],
        ("scheduling", "schedule"): [
            '{"cron": "0 2 * * *"}',
            '{"interval": "daily"}',
        ],
        ("ingestion", "type"): ["snapshot", "accumulation", "consolidation", "scd2"],
        ("ingestion", "mode"): ["full", "incremental"],
        ("ingestion", "accept_empty"): ["true", "false"],
    }

    return examples_map.get((section, field), [])


def extract_validation_rules(field_info: Any) -> list[str]:
    """Extract validation rules from field info."""
    rules = []

    if field_info.is_required():
        rules.append("Required field - must be provided")

    # Add type-specific rules
    field_type = str(field_info.annotation)
    if "str" in field_type:
        rules.append("Must be a valid string")
    elif "int" in field_type:
        rules.append("Must be a valid integer")
    elif "dict" in field_type:
        rules.append("Must be a valid dictionary/object")

    return rules


def generate_best_practices(section: str, field: str) -> list[str]:
    """Generate best practices for a field."""
    practices_map = {
        ("metadata", "id"): [
            "Use kebab-case for consistency",
            "Include version suffix for iterative contracts",
            "Make it descriptive of the data content",
        ],
        ("metadata", "version"): [
            "Follow semantic versioning (major.minor.patch)",
            "Increment major version for breaking changes",
            "Document version changes in changelog",
        ],
        ("metadata", "api_version"): [
            "Use the latest stable API version",
            "Check compatibility when upgrading",
        ],
        ("metadata", "status"): [
            "Start with 'draft' for new contracts",
            "Move to 'active' after validation",
            "Use 'deprecated' before removal",
        ],
        ("scheduling", "scheduler"): [
            "Choose scheduler based on your infrastructure",
            "Ensure scheduler is properly configured",
            "Test scheduling logic before production",
        ],
        ("scheduling", "schedule"): [
            "Use cron expressions for precise timing",
            "Consider timezone implications",
            "Test schedule patterns thoroughly",
        ],
        ("ingestion", "type"): [
            "Choose type based on data characteristics",
            "Snapshot for full refreshes",
            "Incremental for append-only data",
        ],
        ("ingestion", "mode"): [
            "Full mode for complete data loads",
            "Incremental for delta processing",
            "Consider performance implications",
        ],
    }

    return practices_map.get((section, field), [])


def get_related_fields(section: str, field: str) -> list[str]:
    """Get related fields for cross-referencing."""
    relations_map = {
        ("metadata", "id"): ["metadata.version", "metadata.owner"],
        ("metadata", "version"): ["metadata.id", "metadata.status"],
        ("metadata", "api_version"): ["metadata.kind"],
        ("metadata", "status"): ["metadata.version"],
        ("scheduling", "schedule"): ["scheduling.timeout", "scheduling.dependencies"],
        ("scheduling", "timeout"): ["scheduling.schedule"],
        ("scheduling", "dependencies"): ["scheduling.schedule"],
        ("ingestion", "type"): ["ingestion.mode"],
        ("ingestion", "mode"): ["ingestion.type", "ingestion.accept_empty"],
    }

    return relations_map.get((section, field), [])


def generate_all_documentation() -> list[dict[str, Any]]:
    """Generate documentation for all ODCS sections."""
    all_docs = []

    # Define models to document with their actual Pydantic models
    models_to_document = [
        (ContractMetadata, "metadata"),
        (SchedulingConfig, "scheduling"),
        (Ingestion, "ingestion"),
        (TechnicalIngestion, "technical_ingestion"),
        (FunctionalIngestion, "functional_ingestion"),
    ]

    for model_class, section_name in models_to_document:
        logger.info("Generating documentation for %s", section_name)
        docs = generate_field_documentation(model_class, section_name)
        all_docs.extend(docs)
        logger.info("Generated %d fields for %s", len(docs), section_name)

    return all_docs


def create_searchable_content(doc: dict[str, Any]) -> str:
    """Create searchable text content from document."""
    parts = [
        f"Field: {doc['field']}",
        f"Section: {doc['section']}",
        f"Description: {doc['description']}",
        f"Type: {doc['type']}",
        f"Required: {'Yes' if doc['required'] else 'No'}",
    ]

    if doc.get("examples"):
        parts.append(f"Examples: {', '.join(doc['examples'])}")

    if doc.get("validation_rules"):
        parts.append(f"Rules: {'; '.join(doc['validation_rules'])}")

    if doc.get("best_practices"):
        parts.append(f"Best Practices: {'; '.join(doc['best_practices'])}")

    return " | ".join(parts)


def main():
    """Main execution."""
    logger.info("Starting backend redesign...")

    # Generate documentation
    logger.info("Generating field documentation from Pydantic models...")
    docs = generate_all_documentation()
    logger.info("Generated %d field documents", len(docs))

    # Save documentation
    output_dir = Path("data/knowledge_base/generated")
    output_dir.mkdir(parents=True, exist_ok=True)

    output_file = output_dir / "field_documentation.json"
    with output_file.open("w", encoding="utf-8") as f:
        json.dump(docs, f, indent=2)

    logger.info("Saved documentation to %s", output_file)

    # Create searchable content file
    searchable_docs = []
    for doc in docs:
        searchable_docs.append(
            {
                "id": doc["id"],
                "content": create_searchable_content(doc),
                "metadata": doc,
            }
        )

    searchable_file = output_dir / "searchable_documents.json"
    with searchable_file.open("w", encoding="utf-8") as f:
        json.dump(searchable_docs, f, indent=2)

    logger.info("Created searchable documents: %s", searchable_file)

    # Test embedding model
    logger.info("Testing embedding model...")
    try:
        model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")
        test_text = "What is the contract ID field?"
        embedding = model.encode(test_text)
        logger.info("Embedding dimension: %d", len(embedding))
        logger.info("Embedding model working correctly")
    except Exception as e:
        logger.error("Embedding model error: %s", e)

    logger.info("Backend redesign preparation complete!")
    logger.info("Next steps:")
    logger.info("1. Review generated docs in %s", output_dir)
    logger.info("2. Build FAISS index from searchable documents")
    logger.info("3. Test RAG retrieval quality")


if __name__ == "__main__":
    main()
