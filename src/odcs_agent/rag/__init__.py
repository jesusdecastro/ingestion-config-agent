"""
RAG (Retrieval-Augmented Generation) system for ODCS knowledge retrieval.

Provides knowledge base management, document models, and semantic search
capabilities for the Template Knowledge System.
"""

from .models import (
    DocumentType,
    ContentFormat,
    DocumentMetadata,
    DocumentVersion,
    ContentIndex,
    KnowledgeDocument,
    DocumentSearchResult
)
from .knowledge_base import (
    KnowledgeBase,
    ContentIndexer,
    KnowledgeBaseError,
    DocumentNotFoundError
)
from .semantic_search import (
    SemanticSearchEngine,
    SearchQuery
)
from .rag_system import (
    RAGSystem,
    RAGResponse,
    RAGSystemError
)

__all__ = [
    # Document models
    "DocumentType",
    "ContentFormat", 
    "DocumentMetadata",
    "DocumentVersion",
    "ContentIndex",
    "KnowledgeDocument",
    "DocumentSearchResult",
    
    # Knowledge base management
    "KnowledgeBase",
    "ContentIndexer",
    "KnowledgeBaseError",
    "DocumentNotFoundError",
    
    # Semantic search
    "SemanticSearchEngine",
    "SearchQuery",
    
    # RAG System Core
    "RAGSystem",
    "RAGResponse",
    "RAGSystemError"
]
