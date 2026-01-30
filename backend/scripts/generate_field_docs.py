"""Generate field-level documentation from Pydantic models for RAG system."""

import logging
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from backend.models.minimal_contract import MinimalDataContract
from backend.models.odcs_models import (
    ContractMetadata,
    FunctionalIngestion,
    Ingestion,
    SchedulingConfig,
    TechnicalIngestion,
)
from backend.models.source import SourceConfig
from backend.models.target import TargetConfig
from backend.rag.document_generator import PydanticDocumentGenerator
from backend.rag.knowledge_base import KnowledgeBase

logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


def main():
    """Generate field documentation from Pydantic models."""
    logger.info("Starting field documentation generation")

    # Initialize generator
    generator = PydanticDocumentGenerator()

    # Models to document
    models_to_document = [
        (MinimalDataContract, "contract"),
        (ContractMetadata, "metadata"),
        (Ingestion, "ingestion"),
        (SchedulingConfig, "scheduling"),
        (TechnicalIngestion, "technical_ingestion"),
        (FunctionalIngestion, "functional_ingestion"),
        (SourceConfig, "source"),
        (TargetConfig, "target"),
    ]

    all_knowledge_docs = []

    # Generate documentation for each model
    for model, section_name in models_to_document:
        logger.info("Generating documentation for %s", model.__name__)

        try:
            # Generate field documentation
            field_docs = generator.generate_field_documentation(model, section_name)
            logger.info("Generated %d field docs for %s", len(field_docs), section_name)

            # Convert to knowledge documents
            knowledge_docs = generator.generate_knowledge_documents(field_docs)
            all_knowledge_docs.extend(knowledge_docs)

        except Exception as e:
            logger.error("Failed to generate docs for %s: %s", model.__name__, e)
            continue

    logger.info("Generated %d total knowledge documents", len(all_knowledge_docs))

    # Save to knowledge base
    try:
        kb_path = Path("data/knowledge_base")
        kb = KnowledgeBase(storage_path=kb_path)

        # Add documents to knowledge base
        for doc in all_knowledge_docs:
            kb.add_document(doc)

        logger.info("Added %d documents to knowledge base", len(all_knowledge_docs))

        # Save knowledge base
        kb.save_to_disk()
        logger.info("Saved knowledge base to %s", kb_path)

        # Print statistics
        stats = kb.get_statistics()
        logger.info("Knowledge base statistics:")
        logger.info("  Total documents: %d", stats["total_documents"])
        logger.info("  Active documents: %d", stats["active_documents"])
        logger.info("  Document types: %s", stats["documents_by_type"])

    except Exception as e:
        logger.error("Failed to save to knowledge base: %s", e)
        return 1

    logger.info("Field documentation generation complete!")
    return 0


if __name__ == "__main__":
    sys.exit(main())
