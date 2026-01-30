#!/usr/bin/env python3
"""Build optimized FAISS index from generated field documentation.

This script:
1. Loads generated field documentation
2. Creates embeddings for each document
3. Builds FAISS index for fast retrieval
4. Validates index performance
"""

import json
import logging
import sys
import time
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from sentence_transformers import SentenceTransformer

from backend.rag.faiss_store import FAISSVectorStore

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def load_searchable_documents(file_path: Path) -> list[dict]:
    """Load searchable documents from JSON file."""
    with file_path.open("r", encoding="utf-8") as f:
        return json.load(f)


def build_faiss_index(
    documents: list[dict], model: SentenceTransformer, index_path: Path
) -> FAISSVectorStore:
    """Build FAISS index from documents."""
    logger.info("Building FAISS index for %d documents", len(documents))

    # Initialize FAISS store
    embedding_dim = model.get_sentence_embedding_dimension()
    faiss_store = FAISSVectorStore(index_path, dimension=embedding_dim)

    # Clear existing index
    faiss_store.clear()

    # Generate embeddings and add to index
    embeddings = []
    document_ids = []

    start_time = time.time()

    for doc in documents:
        # Generate embedding for searchable content
        content = doc["content"]
        embedding = model.encode(content, convert_to_numpy=True)

        # Normalize embedding
        import numpy as np

        norm = np.linalg.norm(embedding)
        if norm > 0:
            embedding = embedding / norm

        embeddings.append(embedding.tolist())
        document_ids.append(doc["id"])

    # Add all embeddings to FAISS index
    faiss_store.add_embeddings(embeddings, document_ids)

    # Save index to disk
    faiss_store.save_index()

    elapsed_time = time.time() - start_time
    logger.info("Built FAISS index in %.2fs", elapsed_time)
    logger.info("Index size: %d vectors", faiss_store.get_size())

    return faiss_store


def validate_index_performance(
    faiss_store: FAISSVectorStore, model: SentenceTransformer
) -> dict:
    """Validate FAISS index performance with test queries."""
    logger.info("Validating index performance...")

    test_queries = [
        "What is the contract ID field?",
        "How do I configure scheduling?",
        "What are the ingestion types?",
        "What is the metadata section?",
        "How do I set up technical ingestion?",
    ]

    results = {
        "total_queries": len(test_queries),
        "successful_queries": 0,
        "average_latency_ms": 0.0,
        "queries": [],
    }

    total_latency = 0.0

    for query in test_queries:
        start_time = time.time()

        # Generate query embedding
        query_embedding = model.encode(query, convert_to_numpy=True)

        # Normalize
        import numpy as np

        norm = np.linalg.norm(query_embedding)
        if norm > 0:
            query_embedding = query_embedding / norm

        # Search FAISS index
        search_results = faiss_store.search(
            query_embedding.tolist(), k=5, min_score=0.3
        )

        latency = (time.time() - start_time) * 1000  # Convert to ms
        total_latency += latency

        query_result = {
            "query": query,
            "latency_ms": round(latency, 2),
            "results_count": len(search_results),
            "top_result": search_results[0] if search_results else None,
        }

        results["queries"].append(query_result)

        if search_results:
            results["successful_queries"] += 1
            logger.info(
                "Query: '%s' - Found %d results in %.2fms",
                query,
                len(search_results),
                latency,
            )
        else:
            logger.warning("Query: '%s' - No results found", query)

    results["average_latency_ms"] = round(
        total_latency / len(test_queries) if test_queries else 0, 2
    )

    logger.info("Validation complete:")
    logger.info(
        "  Successful queries: %d/%d",
        results["successful_queries"],
        results["total_queries"],
    )
    logger.info("  Average latency: %.2fms", results["average_latency_ms"])

    return results


def main():
    """Main execution."""
    logger.info("Starting FAISS index build...")

    # Load searchable documents
    docs_file = Path("data/knowledge_base/generated/searchable_documents.json")
    if not docs_file.exists():
        logger.error("Searchable documents file not found: %s", docs_file)
        logger.error("Run redesign_backend.py first to generate documents")
        sys.exit(1)

    documents = load_searchable_documents(docs_file)
    logger.info("Loaded %d searchable documents", len(documents))

    # Load embedding model
    logger.info("Loading embedding model...")
    model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")
    logger.info(
        "Model loaded, embedding dimension: %d",
        model.get_sentence_embedding_dimension(),
    )

    # Build FAISS index
    index_path = Path("data/knowledge_base/faiss_index")
    faiss_store = build_faiss_index(documents, model, index_path)

    # Validate performance
    validation_results = validate_index_performance(faiss_store, model)

    # Save validation results
    results_file = Path("data/knowledge_base/generated/faiss_validation.json")
    with results_file.open("w", encoding="utf-8") as f:
        json.dump(validation_results, f, indent=2)

    logger.info("Validation results saved to %s", results_file)

    # Performance check
    if validation_results["average_latency_ms"] < 200:
        logger.info("✅ Performance target met: <200ms average latency")
    else:
        logger.warning(
            "⚠️  Performance target not met: %.2fms > 200ms",
            validation_results["average_latency_ms"],
        )

    if (
        validation_results["successful_queries"]
        >= len(validation_results["queries"]) * 0.8
    ):
        logger.info("✅ Retrieval quality target met: >80%% success rate")
    else:
        logger.warning(
            "⚠️  Retrieval quality target not met: %d/%d queries successful",
            validation_results["successful_queries"],
            len(validation_results["queries"]),
        )

    logger.info("FAISS index build complete!")


if __name__ == "__main__":
    main()
