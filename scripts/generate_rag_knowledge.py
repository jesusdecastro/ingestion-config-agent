"""
Generate RAG knowledge base from Pydantic validators.

Creates structured documentation from ODCS Pydantic models for RAG system.
"""

import logging
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.odcs_agent.templates.odcs_documentation_generator import ODCSDocumentationGenerator
from src.odcs_agent.rag.models import (
    KnowledgeDocument,
    DocumentType,
    DocumentMetadata
)
from src.odcs_agent.rag.semantic_search import SemanticSearchEngine
from src.odcs_agent.rag.faiss_store import FAISSVectorStore

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def generate_knowledge_documents() -> list[KnowledgeDocument]:
    """Generate knowledge documents from ODCS models."""
    logger.info("Generating knowledge documents from Pydantic models...")
    
    generator = ODCSDocumentationGenerator()
    documents = []
    
    # Generate field documentation for each model
    for model_class in generator.core_models:
        model_name = model_class.__name__
        
        # Field documentation
        field_doc = generator.generate_field_documentation(model_class)
        doc_id = f"odcs-fields-{model_name.lower()}"
        
        doc = KnowledgeDocument(
            id=doc_id,
            content=field_doc,
            document_type=DocumentType.SPECIFICATION,
            metadata=DocumentMetadata(
                title=f"{model_name} Field Reference",
                author="ODCS Agent",
                tags=["odcs", "fields", model_name.lower(), "specification"],
                keywords=[model_name, "fields", "schema", "validation"],
                category_path=["ODCS", "Specification", "Fields"],
                quality_score=95,
                complexity_level="intermediate"
            )
        )
        documents.append(doc)
        logger.info("Generated field documentation for %s", model_name)
        
        # Validation documentation
        validation_doc = generator.generate_validation_documentation(model_class)
        doc_id = f"odcs-validation-{model_name.lower()}"
        
        doc = KnowledgeDocument(
            id=doc_id,
            content=validation_doc,
            document_type=DocumentType.BEST_PRACTICE,
            metadata=DocumentMetadata(
                title=f"{model_name} Validation Rules",
                author="ODCS Agent",
                tags=["odcs", "validation", model_name.lower(), "rules"],
                keywords=[model_name, "validation", "rules", "constraints"],
                category_path=["ODCS", "Validation", "Rules"],
                quality_score=90,
                complexity_level="intermediate"
            )
        )
        documents.append(doc)
        logger.info("Generated validation documentation for %s", model_name)
    
    # Generate enum documentation
    enum_doc = generator.generate_enum_documentation()
    doc = KnowledgeDocument(
        id="odcs-enums",
        content=enum_doc,
        document_type=DocumentType.SPECIFICATION,
        metadata=DocumentMetadata(
            title="ODCS Enum Reference",
            author="ODCS Agent",
            tags=["odcs", "enums", "specification", "types"],
            keywords=["enum", "types", "values", "options"],
            category_path=["ODCS", "Specification", "Enums"],
            quality_score=95,
            complexity_level="beginner"
        )
    )
    documents.append(doc)
    logger.info("Generated enum documentation")
    
    # Generate business rules documentation
    business_rules_doc = generator.generate_business_rules_documentation()
    doc = KnowledgeDocument(
        id="odcs-business-rules",
        content=business_rules_doc,
        document_type=DocumentType.BEST_PRACTICE,
        metadata=DocumentMetadata(
            title="ODCS Business Rules",
            author="ODCS Agent",
            tags=["odcs", "business-rules", "validation", "best-practices"],
            keywords=["business rules", "validation", "constraints", "requirements"],
            category_path=["ODCS", "Best Practices", "Business Rules"],
            quality_score=100,
            complexity_level="advanced"
        )
    )
    documents.append(doc)
    logger.info("Generated business rules documentation")
    
    logger.info("Generated %d knowledge documents", len(documents))
    return documents


def build_faiss_index(
    documents: list[KnowledgeDocument],
    index_path: Path,
    search_engine: SemanticSearchEngine
) -> None:
    """Build and persist FAISS index."""
    logger.info("Building FAISS index...")
    
    # Create FAISS store
    faiss_store = FAISSVectorStore(index_path, dimension=search_engine.embedding_dimension)
    
    # Generate embeddings
    embeddings = []
    doc_ids = []
    
    for doc in documents:
        try:
            embedding = search_engine.embed_document(doc)
            embeddings.append(embedding)
            doc_ids.append(doc.id)
            logger.debug("Generated embedding for %s", doc.id)
        except Exception as e:
            logger.error("Failed to generate embedding for %s: %s", doc.id, e)
    
    # Add to FAISS index
    if embeddings:
        faiss_store.add_embeddings(embeddings, doc_ids)
        faiss_store.save_index()
        logger.info("FAISS index built with %d vectors", len(embeddings))
    else:
        logger.warning("No embeddings generated")


def main():
    """Main execution."""
    logger.info("=== Starting RAG Knowledge Base Generation ===")
    
    # Paths
    base_path = Path(__file__).parent.parent
    kb_path = base_path / "data" / "knowledge_base"
    faiss_path = kb_path / "faiss_index"
    
    # Create directories
    kb_path.mkdir(parents=True, exist_ok=True)
    faiss_path.mkdir(parents=True, exist_ok=True)
    
    # Generate documents
    documents = generate_knowledge_documents()
    
    # Initialize search engine
    search_engine = SemanticSearchEngine(
        model_name="all-MiniLM-L6-v2",
        cache_dir=base_path / "data" / "models"
    )
    
    # Build FAISS index
    build_faiss_index(documents, faiss_path, search_engine)
    
    # Save documents as JSON for reference
    docs_file = kb_path / "documents.json"
    docs_data = [
        {
            "id": doc.id,
            "content": doc.content,
            "document_type": doc.document_type,  # Already a string due to use_enum_values
            "metadata": {
                "title": doc.metadata.title,
                "author": doc.metadata.author,
                "tags": doc.metadata.tags,
                "keywords": doc.metadata.keywords,
                "category_path": doc.metadata.category_path,
                "quality_score": doc.metadata.quality_score,
                "complexity_level": doc.metadata.complexity_level
            }
        }
        for doc in documents
    ]
    
    import json
    with open(docs_file, 'w', encoding='utf-8') as f:
        json.dump(docs_data, f, indent=2, ensure_ascii=False)
    
    logger.info("=== RAG Knowledge Base Generation Complete ===")
    logger.info("Documents: %d", len(documents))
    logger.info("Location: %s", kb_path)
    logger.info("FAISS Index: %s", faiss_path)
    logger.info("Documents JSON: %s", docs_file)


if __name__ == "__main__":
    main()
