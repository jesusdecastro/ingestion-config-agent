"""
Ingest manual documentation into RAG knowledge base.

Loads rich markdown documents from data/knowledge_base/ and adds them to FAISS index.
"""

import logging
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.odcs_agent.rag.faiss_store import FAISSVectorStore
from src.odcs_agent.rag.models import DocumentMetadata, DocumentType, KnowledgeDocument
from src.odcs_agent.rag.semantic_search import SemanticSearchEngine

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def load_markdown_documents(kb_path: Path) -> list[KnowledgeDocument]:
    """Load markdown documents from knowledge base directories."""
    documents = []

    # Documentation directory
    doc_dir = kb_path / "documentation"
    if doc_dir.exists():
        for md_file in doc_dir.glob("*.md"):
            content = md_file.read_text(encoding="utf-8")

            # Skip empty files
            if not content or not content.strip():
                logger.warning("Skipping empty file: %s", md_file.name)
                continue

            doc_id = f"doc-{md_file.stem}"

            # Determine complexity based on content length
            complexity = (
                "beginner"
                if len(content) < 5000
                else "intermediate" if len(content) < 15000 else "advanced"
            )

            doc = KnowledgeDocument(
                id=doc_id,
                content=content,
                document_type=DocumentType.SPECIFICATION,
                metadata=DocumentMetadata(
                    title=md_file.stem.replace("_", " ").title(),
                    author="ODCS Team",
                    tags=["odcs", "documentation", md_file.stem.split("_")[0]],
                    keywords=[
                        word for word in md_file.stem.split("_") if len(word) > 3
                    ],
                    category_path=["ODCS", "Documentation"],
                    quality_score=95,
                    complexity_level=complexity,
                ),
            )
            documents.append(doc)
            logger.info("Loaded documentation: %s", md_file.name)

    # Examples directory
    examples_dir = kb_path / "examples"
    if examples_dir.exists():
        for md_file in examples_dir.glob("*.md"):
            content = md_file.read_text(encoding="utf-8")

            # Skip empty files
            if not content or not content.strip():
                logger.warning("Skipping empty file: %s", md_file.name)
                continue

            doc_id = f"example-{md_file.stem}"

            doc = KnowledgeDocument(
                id=doc_id,
                content=content,
                document_type=DocumentType.EXAMPLE,
                metadata=DocumentMetadata(
                    title=md_file.stem.replace("_", " ").title(),
                    author="ODCS Team",
                    tags=["odcs", "example", "contract"],
                    keywords=["example", "contract", "complete"],
                    category_path=["ODCS", "Examples"],
                    quality_score=100,
                    complexity_level="intermediate",
                ),
            )
            documents.append(doc)
            logger.info("Loaded example: %s", md_file.name)

    # Best practices directory
    bp_dir = kb_path / "best_practices"
    if bp_dir.exists():
        for md_file in bp_dir.glob("*.md"):
            content = md_file.read_text(encoding="utf-8")

            # Skip empty files
            if not content or not content.strip():
                logger.warning("Skipping empty file: %s", md_file.name)
                continue

            doc_id = f"bp-{md_file.stem}"

            doc = KnowledgeDocument(
                id=doc_id,
                content=content,
                document_type=DocumentType.BEST_PRACTICE,
                metadata=DocumentMetadata(
                    title=md_file.stem.replace("_", " ").title(),
                    author="ODCS Team",
                    tags=["odcs", "best-practice", "validation"],
                    keywords=[
                        word for word in md_file.stem.split("_") if len(word) > 3
                    ],
                    category_path=["ODCS", "Best Practices"],
                    quality_score=100,
                    complexity_level="intermediate",
                ),
            )
            documents.append(doc)
            logger.info("Loaded best practice: %s", md_file.name)

    return documents


def add_to_faiss_index(
    documents: list[KnowledgeDocument],
    index_path: Path,
    search_engine: SemanticSearchEngine,
) -> None:
    """Add documents to existing FAISS index."""
    logger.info("Adding %d documents to FAISS index...", len(documents))

    # Load existing FAISS store
    faiss_store = FAISSVectorStore(
        index_path, dimension=search_engine.embedding_dimension
    )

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
        logger.info("Added %d vectors to FAISS index", len(embeddings))
    else:
        logger.warning("No embeddings generated")


def update_documents_json(
    new_documents: list[KnowledgeDocument], kb_path: Path
) -> None:
    """Update documents.json with new documents."""
    import json

    docs_file = kb_path / "documents.json"

    # Load existing documents
    existing_docs = []
    if docs_file.exists():
        with open(docs_file, "r", encoding="utf-8") as f:
            existing_docs = json.load(f)

    # Add new documents
    for doc in new_documents:
        doc_data = {
            "id": doc.id,
            "content": doc.content,
            "document_type": doc.document_type,
            "metadata": {
                "title": doc.metadata.title,
                "author": doc.metadata.author,
                "tags": doc.metadata.tags,
                "keywords": doc.metadata.keywords,
                "category_path": doc.metadata.category_path,
                "quality_score": doc.metadata.quality_score,
                "complexity_level": doc.metadata.complexity_level,
            },
        }
        existing_docs.append(doc_data)

    # Save updated documents
    with open(docs_file, "w", encoding="utf-8") as f:
        json.dump(existing_docs, f, indent=2, ensure_ascii=False)

    logger.info("Updated documents.json with %d new documents", len(new_documents))


def main():
    """Main execution."""
    logger.info("=== Ingesting Manual Documentation ===")

    # Paths
    base_path = Path(__file__).parent.parent
    kb_path = base_path / "data" / "knowledge_base"
    faiss_path = kb_path / "faiss_index"

    # Load manual documents
    documents = load_markdown_documents(kb_path)

    if not documents:
        logger.warning("No manual documents found to ingest")
        return

    logger.info("Found %d manual documents", len(documents))

    # Initialize search engine with Bedrock
    search_engine = SemanticSearchEngine(
        embedding_provider="bedrock",
        model_name="amazon.titan-embed-text-v2:0",
        aws_region="eu-west-1",
    )

    # Add to FAISS index
    add_to_faiss_index(documents, faiss_path, search_engine)

    # Update documents.json
    update_documents_json(documents, kb_path)

    logger.info("=== Manual Documentation Ingestion Complete ===")
    logger.info("Total documents added: %d", len(documents))
    logger.info("FAISS Index: %s", faiss_path)


if __name__ == "__main__":
    main()
