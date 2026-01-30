"""
RAG (Retrieval-Augmented Generation) system for ODCS knowledge retrieval.

Provides knowledge base management, document models, and semantic search
capabilities for the Template Knowledge System.
"""

from .document_generator import (
    FieldDocumentation,
    PydanticDocumentGenerator,
)
from .knowledge_base import (
    ContentIndexer,
    DocumentNotFoundError,
    KnowledgeBase,
    KnowledgeBaseError,
)
from .models import (
    ContentFormat,
    ContentIndex,
    DocumentMetadata,
    DocumentSearchResult,
    DocumentType,
    DocumentVersion,
    KnowledgeDocument,
)
from .rag_system import RAGResponse, RAGSystem, RAGSystemError
from .semantic_search import SearchQuery, SemanticSearchEngine

__all__ = [
    "ContentFormat",
    "ContentIndex",
    "ContentIndexer",
    "DocumentMetadata",
    "DocumentNotFoundError",
    "DocumentSearchResult",
    # Document models
    "DocumentType",
    "DocumentVersion",
    # Document generation
    "FieldDocumentation",
    # Knowledge base management
    "KnowledgeBase",
    "KnowledgeBaseError",
    "KnowledgeDocument",
    "PydanticDocumentGenerator",
    "RAGResponse",
    # RAG System Core
    "RAGSystem",
    "RAGSystemError",
    "SearchQuery",
    # Semantic search
    "SemanticSearchEngine",
]
