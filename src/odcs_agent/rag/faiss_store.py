"""
FAISS vector store for persistent embeddings.

Provides efficient vector similarity search with disk persistence.
"""

import logging
import pickle
from pathlib import Path
from typing import Optional

import numpy as np

logger = logging.getLogger(__name__)


class FAISSVectorStore:
    """FAISS-based vector store with persistence."""

    def __init__(self, index_path: Path, dimension: int = 384):
        """
        Initialize FAISS vector store.

        :param index_path: Path to store FAISS index
        :param dimension: Embedding dimension
        """
        self.index_path = Path(index_path)
        self.dimension = dimension
        self.index = None
        self.document_ids: list[str] = []
        
        # Ensure directory exists
        self.index_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Load existing index if available
        self._load_index()
    
    def _load_index(self) -> None:
        """Load FAISS index from disk if exists."""
        try:
            import faiss
            
            index_file = self.index_path / "faiss.index"
            metadata_file = self.index_path / "metadata.pkl"
            
            if index_file.exists() and metadata_file.exists():
                # Load FAISS index
                self.index = faiss.read_index(str(index_file))
                
                # Load metadata
                with open(metadata_file, 'rb') as f:
                    metadata = pickle.load(f)
                    self.document_ids = metadata.get('document_ids', [])
                    self.dimension = metadata.get('dimension', self.dimension)
                
                logger.info(
                    "Loaded FAISS index with %d vectors from %s",
                    len(self.document_ids),
                    index_file
                )
            else:
                # Create new index
                self.index = faiss.IndexFlatIP(self.dimension)  # Inner product (cosine similarity)
                logger.info("Created new FAISS index with dimension %d", self.dimension)
        
        except ImportError:
            logger.error("FAISS not installed. Install with: pip install faiss-cpu")
            raise
        except Exception as e:
            logger.error("Failed to load FAISS index: %s", e)
            # Create new index on error
            import faiss
            self.index = faiss.IndexFlatIP(self.dimension)
    
    def save_index(self) -> None:
        """Save FAISS index to disk."""
        try:
            import faiss
            
            index_file = self.index_path / "faiss.index"
            metadata_file = self.index_path / "metadata.pkl"
            
            # Save FAISS index
            faiss.write_index(self.index, str(index_file))
            
            # Save metadata
            metadata = {
                'document_ids': self.document_ids,
                'dimension': self.dimension
            }
            with open(metadata_file, 'wb') as f:
                pickle.dump(metadata, f)
            
            logger.info("Saved FAISS index with %d vectors to %s", len(self.document_ids), index_file)
        
        except Exception as e:
            logger.error("Failed to save FAISS index: %s", e)
            raise
    
    def add_embeddings(self, embeddings: list[list[float]], document_ids: list[str]) -> None:
        """
        Add embeddings to index.

        :param embeddings: List of embedding vectors
        :param document_ids: Corresponding document IDs
        """
        if len(embeddings) != len(document_ids):
            raise ValueError("Number of embeddings must match number of document IDs")
        
        if not embeddings:
            return
        
        # Convert to numpy array and normalize
        vectors = np.array(embeddings, dtype=np.float32)
        
        # Normalize vectors for cosine similarity
        norms = np.linalg.norm(vectors, axis=1, keepdims=True)
        vectors = vectors / norms
        
        # Add to index
        self.index.add(vectors)
        self.document_ids.extend(document_ids)
        
        logger.debug("Added %d embeddings to FAISS index", len(embeddings))
    
    def search(
        self,
        query_embedding: list[float],
        k: int = 10,
        min_score: float = 0.3
    ) -> list[tuple[str, float]]:
        """
        Search for similar vectors.

        :param query_embedding: Query embedding vector
        :param k: Number of results to return
        :param min_score: Minimum similarity score
        :returns: List of (document_id, score) tuples
        """
        if not self.document_ids:
            return []
        
        # Convert to numpy and normalize
        query_vector = np.array([query_embedding], dtype=np.float32)
        norm = np.linalg.norm(query_vector)
        if norm > 0:
            query_vector = query_vector / norm
        
        # Search
        scores, indices = self.index.search(query_vector, min(k, len(self.document_ids)))
        
        # Filter and format results
        results = []
        for score, idx in zip(scores[0], indices[0]):
            if idx >= 0 and idx < len(self.document_ids):
                # Convert inner product to similarity score [0, 1]
                similarity = float((score + 1.0) / 2.0)
                
                if similarity >= min_score:
                    results.append((self.document_ids[idx], similarity))
        
        return results
    
    def get_size(self) -> int:
        """Get number of vectors in index."""
        return len(self.document_ids)
    
    def clear(self) -> None:
        """Clear all vectors from index."""
        import faiss
        self.index = faiss.IndexFlatIP(self.dimension)
        self.document_ids = []
        logger.info("Cleared FAISS index")
