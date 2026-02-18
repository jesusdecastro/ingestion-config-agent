"""
Script to reingest all knowledge base documents into FAISS vector store.

This script:
1. Clears existing FAISS index
2. Reloads all documents from knowledge base
3. Regenerates embeddings using Bedrock
4. Rebuilds FAISS index
5. Saves updated index to disk
"""

import logging
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from backend.config import AppConfig
from backend.rag.knowledge_base import KnowledgeBase
from backend.rag.rag_system import RAGSystem

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


def main():
    """Reingest all knowledge base documents."""
    try:
        # Load configuration
        config = AppConfig()
        kb_path = Path(config.knowledge_base_dir)
        
        logger.info("=" * 80)
        logger.info("ODCS Knowledge Base Reingestion")
        logger.info("=" * 80)
        logger.info(f"Knowledge base path: {kb_path}")
        
        # Step 1: Initialize Knowledge Base
        logger.info("\n[1/5] Initializing Knowledge Base...")
        knowledge_base = KnowledgeBase(storage_path=kb_path)
        
        # Get document count
        doc_count = len(knowledge_base._documents)
        logger.info(f"Found {doc_count} documents in knowledge base")
        
        if doc_count == 0:
            logger.warning("No documents found in knowledge base!")
            logger.info("Please add documents to data/knowledge_base/ first")
            return
        
        # List document categories
        categories = {}
        for doc_id, doc in knowledge_base._documents.items():
            category = doc.metadata.category_path[0] if doc.metadata.category_path else "uncategorized"
            categories[category] = categories.get(category, 0) + 1
        
        logger.info("\nDocument categories:")
        for category, count in sorted(categories.items()):
            logger.info(f"  - {category}: {count} documents")
        
        # Step 2: Initialize RAG System with Bedrock
        logger.info("\n[2/5] Initializing RAG System with Bedrock embeddings...")
        rag_system = RAGSystem(
            storage_path=kb_path,
            use_faiss=True,
            use_bedrock_embeddings=True,
            aws_region=config.aws.region,
            model_name="amazon.titan-embed-text-v2:0",
        )
        
        logger.info("RAG system initialized successfully")
        
        # Step 3: Clear existing FAISS index
        logger.info("\n[3/5] Clearing existing FAISS index...")
        faiss_index_path = kb_path / "faiss_index" / "faiss.index"
        if faiss_index_path.exists():
            logger.info(f"Removing existing index: {faiss_index_path}")
            faiss_index_path.unlink()
        
        # Step 4: Rebuild FAISS index
        logger.info("\n[4/5] Rebuilding FAISS index with Bedrock embeddings...")
        logger.info("This may take a few minutes depending on document count...")
        
        # Force rebuild by clearing and reinitializing
        if rag_system.faiss_store:
            # Clear existing store
            rag_system.faiss_store = None
        
        # Reinitialize - this will rebuild the index
        from backend.rag.faiss_store import FAISSVectorStore
        from backend.rag.bedrock_embeddings import (
            BedrockEmbeddingEngine,
            BedrockEmbeddingConfig,
        )
        
        embedding_config = BedrockEmbeddingConfig(
            model_id="amazon.titan-embed-text-v2:0",
            region_name=config.aws.region,
            dimensions=1024,
            normalize=True,
        )
        
        embedding_engine = BedrockEmbeddingEngine(config=embedding_config)
        
        # Clear and rebuild FAISS store
        faiss_store = FAISSVectorStore(
            index_path=kb_path / "faiss_index",
            dimension=1024,
        )
        
        # Get all documents and generate embeddings
        logger.info("Generating embeddings for all documents...")
        documents = list(knowledge_base._documents.values())
        
        embeddings = []
        doc_ids = []
        
        for i, doc in enumerate(documents, 1):
            try:
                logger.info(f"Processing document {i}/{len(documents)}: {doc.metadata.title}")
                
                # Create text for embedding (title + content)
                text = f"{doc.metadata.title}\n\n{doc.content}"
                embedding = embedding_engine.embed_text(text)
                
                embeddings.append(embedding)
                doc_ids.append(doc.id)
                
            except Exception as e:
                logger.warning(f"Failed to embed document {doc.id}: {e}")
                continue
        
        # Add all embeddings to FAISS
        if embeddings:
            faiss_store.add_embeddings(embeddings, doc_ids)
            faiss_store.save_index()
            logger.info(f"Added {len(embeddings)} embeddings to FAISS index")
        
        vector_count = faiss_store.get_size()
        logger.info(f"FAISS index rebuilt with {vector_count} vectors")
        
        # Step 5: Test the index
        logger.info("\n[5/5] Testing FAISS index...")
        test_query = "What are the required fields in metadata section?"
        
        try:
            # Test with direct FAISS search
            query_embedding = embedding_engine.embed_text(test_query)
            results = faiss_store.search(query_embedding, k=3, min_score=0.3)
            
            logger.info(f"\nTest query: '{test_query}'")
            logger.info(f"Found {len(results)} results")
            
            if results:
                logger.info("\nTop results:")
                for i, (doc_id, score) in enumerate(results, 1):
                    doc = knowledge_base._documents.get(doc_id)
                    if doc:
                        logger.info(f"  {i}. {doc.metadata.title} (score: {score:.2f})")
            
        except Exception as e:
            logger.error(f"Test query failed: {e}")
        
        # Summary
        logger.info("\n" + "=" * 80)
        logger.info("REINGESTION COMPLETE")
        logger.info("=" * 80)
        logger.info(f"✓ Documents processed: {doc_count}")
        logger.info(f"✓ Vectors generated: {vector_count}")
        logger.info(f"✓ FAISS index saved: {faiss_index_path}")
        logger.info("\nThe knowledge base is ready for use!")
        
    except Exception as e:
        logger.error(f"\n✗ Reingestion failed: {e}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
