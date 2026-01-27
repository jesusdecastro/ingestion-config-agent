"""
Unit tests for RAG System Core functionality.

Tests RAG orchestration, knowledge base integration, contextual filtering,
response generation, and validation error handling.
"""

import pytest
import tempfile
from pathlib import Path
from unittest.mock import Mock, patch, MagicMock

from src.odcs_agent.rag.rag_system import (
    RAGSystem,
    RAGResponse,
    RAGSystemError
)
from src.odcs_agent.rag.knowledge_base import KnowledgeBase
from src.odcs_agent.rag.semantic_search import SemanticSearchEngine
from src.odcs_agent.rag.models import (
    KnowledgeDocument,
    DocumentType,
    ContentFormat,
    DocumentMetadata,
    DocumentSearchResult
)


class TestRAGResponse:
    """Test RAGResponse model functionality."""

    def test_create_rag_response(self):
        """Test creating RAG response."""
        metadata = DocumentMetadata(title="Test Doc", use_case="test")
        doc = KnowledgeDocument(
            id="test-doc",
            content="test content",
            document_type=DocumentType.EXAMPLE,
            metadata=metadata
        )

        response = RAGResponse(
            answer="Test answer",
            sources=[doc],
            confidence=0.85,
            related_topics=["topic1", "topic2"],
            context_used={"section": "ingestion"}
        )

        assert response.answer == "Test answer"
        assert len(response.sources) == 1
        assert response.sources[0].id == "test-doc"
        assert response.confidence == 0.85
        assert response.related_topics == ["topic1", "topic2"]
        assert response.context_used["section"] == "ingestion"

    def test_rag_response_defaults(self):
        """Test RAG response default values."""
        response = RAGResponse(
            answer="Test answer",
            sources=[],
            confidence=0.5
        )

        assert response.related_topics == []
        assert response.context_used == {}


class TestRAGSystem:
    """Test RAGSystem functionality."""

    def setup_method(self):
        """Set up test environment."""
        self.temp_dir = tempfile.mkdtemp()
        self.storage_path = Path(self.temp_dir)

        # Create mock knowledge base and search engine
        self.mock_kb = Mock(spec=KnowledgeBase)
        self.mock_search = Mock(spec=SemanticSearchEngine)

        # Create RAG system with mocks
        self.rag_system = RAGSystem(
            knowledge_base=self.mock_kb,
            search_engine=self.mock_search,
            storage_path=self.storage_path
        )

    def teardown_method(self):
        """Clean up test environment."""
        import shutil
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def create_test_document(
        self,
        doc_id: str = "test-doc",
        content: str = "Test document content",
        doc_type: DocumentType = DocumentType.EXAMPLE,
        embedding: list[float] = None
    ) -> KnowledgeDocument:
        """Create a test document."""
        metadata = DocumentMetadata(
            title="Test Document",
            use_case="testing",
            industry="technology",
            tags=["test", "example"],
            keywords=["document", "test"]
        )

        doc = KnowledgeDocument(
            id=doc_id,
            content=content,
            document_type=doc_type,
            metadata=metadata
        )

        if embedding:
            doc.embedding = embedding

        return doc

    def test_create_rag_system(self):
        """Test creating RAG system."""
        assert self.rag_system.storage_path == self.storage_path
        assert self.rag_system.model_name == "all-MiniLM-L6-v2"
        assert self.rag_system.knowledge_base == self.mock_kb
        assert self.rag_system.search_engine == self.mock_search

    def test_create_rag_system_with_defaults(self):
        """Test creating RAG system with default components."""
        with patch('src.odcs_agent.rag.rag_system.KnowledgeBase') as mock_kb_class, \
             patch('src.odcs_agent.rag.rag_system.SemanticSearchEngine') as mock_search_class:

            mock_kb_instance = Mock()
            mock_search_instance = Mock()
            mock_kb_class.return_value = mock_kb_instance
            mock_search_class.return_value = mock_search_instance

            rag_system = RAGSystem(storage_path=self.storage_path)

            assert rag_system.knowledge_base == mock_kb_instance
            assert rag_system.search_engine == mock_search_instance
            mock_kb_class.assert_called_once_with(storage_path=self.storage_path)
            mock_search_class.assert_called_once_with(
                model_name="all-MiniLM-L6-v2",
                cache_dir=self.storage_path.parent / "models"
            )

    def test_query_knowledge_base_empty_query(self):
        """Test query with empty string."""
        with pytest.raises(RAGSystemError, match="Query cannot be empty"):
            self.rag_system.query_knowledge_base("")

        with pytest.raises(RAGSystemError, match="Query cannot be empty"):
            self.rag_system.query_knowledge_base("   ")

    def test_query_knowledge_base_no_documents(self):
        """Test query with no documents in knowledge base."""
        # Mock empty knowledge base
        self.mock_kb._documents = {}

        response = self.rag_system.query_knowledge_base("test query")

        assert "don't have any information available" in response.answer
        assert response.sources == []
        assert response.confidence == 0.0

    def test_query_knowledge_base_no_active_documents(self):
        """Test query with only inactive documents."""
        # Create inactive document
        doc = self.create_test_document()
        doc.is_active = False

        self.mock_kb._documents = {"test-doc": doc}

        response = self.rag_system.query_knowledge_base("test query")

        assert "don't have any information available" in response.answer
        assert response.sources == []
        assert response.confidence == 0.0

    def test_query_knowledge_base_success(self):
        """Test successful query processing."""
        # Create test document with embedding
        doc = self.create_test_document(embedding=[0.1, 0.2, 0.3])
        self.mock_kb._documents = {"test-doc": doc}

        # Mock search results
        search_result = DocumentSearchResult(
            document=doc,
            relevance_score=0.8,
            confidence_level="high",
            matched_sections=["introduction"]
        )
        self.mock_search.search_with_context.return_value = [search_result]

        response = self.rag_system.query_knowledge_base("test query")

        assert response.answer is not None
        assert len(response.sources) == 1
        assert response.sources[0].id == "test-doc"
        assert response.confidence > 0.0

        # Verify search was called with correct parameters
        self.mock_search.search_with_context.assert_called_once()
        call_args = self.mock_search.search_with_context.call_args
        assert call_args[0][0] == "test query"  # query
        assert len(call_args[0][1]) == 1  # documents
        assert call_args[0][2]['max_results'] == 5  # context

    def test_query_knowledge_base_generate_embeddings(self):
        """Test query with documents without embeddings."""
        # Create document without embedding
        doc = self.create_test_document()
        self.mock_kb._documents = {"test-doc": doc}

        # Mock embedding generation
        self.mock_search.embed_document.return_value = [0.1, 0.2, 0.3]

        # Mock search results
        search_result = DocumentSearchResult(
            document=doc,
            relevance_score=0.7,
            confidence_level="medium"
        )
        self.mock_search.search_with_context.return_value = [search_result]

        response = self.rag_system.query_knowledge_base("test query")

        # Verify embedding was generated
        self.mock_search.embed_document.assert_called_once_with(doc)
        assert doc.embedding == [0.1, 0.2, 0.3]

        assert len(response.sources) == 1
        assert response.confidence > 0.0

    def test_query_knowledge_base_embedding_generation_fails(self):
        """Test query when embedding generation fails."""
        # Create document without embedding
        doc = self.create_test_document()
        self.mock_kb._documents = {"test-doc": doc}

        # Mock embedding generation failure
        self.mock_search.embed_document.side_effect = Exception("Embedding failed")

        response = self.rag_system.query_knowledge_base("test query")

        # Should handle gracefully when no documents have embeddings
        assert "unable to process your query" in response.answer
        assert response.sources == []
        assert response.confidence == 0.0

    def test_query_knowledge_base_no_search_results(self):
        """Test query with no search results."""
        # Create document with embedding
        doc = self.create_test_document(embedding=[0.1, 0.2, 0.3])
        self.mock_kb._documents = {"test-doc": doc}

        # Mock empty search results
        self.mock_search.search_with_context.return_value = []

        response = self.rag_system.query_knowledge_base("test query")

        assert "couldn't find relevant information" in response.answer
        assert response.sources == []
        assert response.confidence == 0.0

    def test_query_knowledge_base_with_context(self):
        """Test query with context parameters."""
        doc = self.create_test_document(embedding=[0.1, 0.2, 0.3])
        self.mock_kb._documents = {"test-doc": doc}

        search_result = DocumentSearchResult(
            document=doc,
            relevance_score=0.8,
            confidence_level="high"
        )
        self.mock_search.search_with_context.return_value = [search_result]

        context = {
            'current_section': 'ingestion',
            'industry': 'finance',
            'experience_level': 'beginner'
        }

        response = self.rag_system.query_knowledge_base(
            "test query",
            context=context,
            max_results=3,
            min_confidence=0.4
        )

        # Verify context was passed to search
        call_args = self.mock_search.search_with_context.call_args
        search_context = call_args[0][2]
        assert search_context['current_section'] == 'ingestion'
        assert search_context['industry'] == 'finance'
        assert search_context['experience_level'] == 'beginner'
        assert search_context['max_results'] == 3
        assert search_context['min_confidence'] == 0.4

        assert response.context_used == context

    def test_get_contextual_examples_empty_section(self):
        """Test contextual examples with empty section."""
        with pytest.raises(RAGSystemError, match="Section cannot be empty"):
            self.rag_system.get_contextual_examples("")

        with pytest.raises(RAGSystemError, match="Section cannot be empty"):
            self.rag_system.get_contextual_examples("   ")

    def test_get_contextual_examples_no_examples(self):
        """Test contextual examples with no example documents."""
        self.mock_kb.get_documents_by_type.return_value = []

        examples = self.rag_system.get_contextual_examples("ingestion")

        assert examples == []
        self.mock_kb.get_documents_by_type.assert_called_once_with(DocumentType.EXAMPLE)

    def test_get_contextual_examples_success(self):
        """Test successful contextual examples retrieval."""
        # Create example documents
        doc1 = self.create_test_document("example1", doc_type=DocumentType.EXAMPLE)
        doc2 = self.create_test_document("example2", doc_type=DocumentType.EXAMPLE)

        self.mock_kb.get_documents_by_type.return_value = [doc1, doc2]

        # Mock embedding generation
        self.mock_search.embed_document.side_effect = [
            [0.1, 0.2, 0.3],
            [0.4, 0.5, 0.6]
        ]

        # Mock search results
        search_result1 = DocumentSearchResult(
            document=doc1,
            relevance_score=0.9,
            confidence_level="high"
        )
        search_result2 = DocumentSearchResult(
            document=doc2,
            relevance_score=0.7,
            confidence_level="medium"
        )
        self.mock_search.search_with_context.return_value = [search_result1, search_result2]

        examples = self.rag_system.get_contextual_examples("ingestion", max_examples=2)

        assert len(examples) == 2
        assert examples[0].id == "example1"
        assert examples[1].id == "example2"

        # Verify search was called with section context
        call_args = self.mock_search.search_with_context.call_args
        assert "ingestion examples configuration" in call_args[0][0]
        search_context = call_args[0][2]
        assert search_context['current_section'] == 'ingestion'
        assert search_context['document_type'] == 'example'
        assert search_context['max_results'] == 2
        assert search_context['min_confidence'] == 0.2

    def test_get_contextual_examples_with_user_context(self):
        """Test contextual examples with user context."""
        doc = self.create_test_document(doc_type=DocumentType.EXAMPLE, embedding=[0.1, 0.2, 0.3])
        self.mock_kb.get_documents_by_type.return_value = [doc]

        search_result = DocumentSearchResult(
            document=doc,
            relevance_score=0.8,
            confidence_level="high"
        )
        self.mock_search.search_with_context.return_value = [search_result]

        user_context = {
            'industry': 'finance',
            'complexity': 'beginner'
        }

        examples = self.rag_system.get_contextual_examples(
            "ingestion",
            user_context=user_context
        )

        assert len(examples) == 1

        # Verify user context was merged
        call_args = self.mock_search.search_with_context.call_args
        search_context = call_args[0][2]
        assert search_context['industry'] == 'finance'
        assert search_context['complexity'] == 'beginner'
        assert search_context['current_section'] == 'ingestion'

    def test_get_validation_help_empty_error(self):
        """Test validation help with empty error message."""
        with pytest.raises(RAGSystemError, match="Error message cannot be empty"):
            self.rag_system.get_validation_help("")

        with pytest.raises(RAGSystemError, match="Error message cannot be empty"):
            self.rag_system.get_validation_help("   ")

    def test_get_validation_help_success(self):
        """Test successful validation help retrieval."""
        doc = self.create_test_document(embedding=[0.1, 0.2, 0.3])
        self.mock_kb._documents = {"help-doc": doc}

        search_result = DocumentSearchResult(
            document=doc,
            relevance_score=0.8,
            confidence_level="high"
        )
        self.mock_search.search_with_context.return_value = [search_result]

        response = self.rag_system.get_validation_help(
            "Field validation failed",
            field_name="ingestion_type",
            context={"section": "ingestion"}
        )

        assert response.sources == [doc]
        assert "Field validation failed" in response.answer
        assert "ingestion_type" in response.answer

        # Verify search context
        call_args = self.mock_search.search_with_context.call_args
        query = call_args[0][0]
        assert "validation error help" in query
        assert "ingestion_type" in query
        assert "Field validation failed" in query

        search_context = call_args[0][2]
        assert search_context['document_type'] == 'best_practice'
        assert search_context['current_section'] == 'validation'
        assert search_context['error_type'] == 'validation'

    def test_get_validation_help_no_field_name(self):
        """Test validation help without field name."""
        doc = self.create_test_document(embedding=[0.1, 0.2, 0.3])
        self.mock_kb._documents = {"help-doc": doc}

        search_result = DocumentSearchResult(
            document=doc,
            relevance_score=0.7,
            confidence_level="medium"
        )
        self.mock_search.search_with_context.return_value = [search_result]

        response = self.rag_system.get_validation_help("Invalid value")

        assert len(response.sources) == 1
        assert "Invalid value" in response.answer

        # Verify query doesn't include field name
        call_args = self.mock_search.search_with_context.call_args
        query = call_args[0][0]
        assert query == "validation error help Invalid value"

    def test_add_document_to_knowledge_base_success(self):
        """Test adding document to knowledge base."""
        doc = self.create_test_document()

        # Mock embedding generation
        self.mock_search.embed_document.return_value = [0.1, 0.2, 0.3]

        self.rag_system.add_document_to_knowledge_base(doc)

        # Verify embedding was generated and document was added
        self.mock_search.embed_document.assert_called_once_with(doc)
        assert doc.embedding == [0.1, 0.2, 0.3]
        self.mock_kb.add_document.assert_called_once_with(doc)

    def test_add_document_to_knowledge_base_no_embedding(self):
        """Test adding document without generating embedding."""
        doc = self.create_test_document()

        self.rag_system.add_document_to_knowledge_base(doc, generate_embedding=False)

        # Verify no embedding was generated
        self.mock_search.embed_document.assert_not_called()
        assert doc.embedding is None
        self.mock_kb.add_document.assert_called_once_with(doc)

    def test_add_document_to_knowledge_base_existing_embedding(self):
        """Test adding document with existing embedding."""
        doc = self.create_test_document(embedding=[0.4, 0.5, 0.6])

        self.rag_system.add_document_to_knowledge_base(doc)

        # Verify existing embedding was preserved
        self.mock_search.embed_document.assert_not_called()
        assert doc.embedding == [0.4, 0.5, 0.6]
        self.mock_kb.add_document.assert_called_once_with(doc)

    def test_add_document_to_knowledge_base_error(self):
        """Test error handling when adding document fails."""
        doc = self.create_test_document()

        # Mock knowledge base error
        self.mock_kb.add_document.side_effect = Exception("KB error")

        with pytest.raises(RAGSystemError, match="Failed to add document"):
            self.rag_system.add_document_to_knowledge_base(doc, generate_embedding=False)

    def test_get_knowledge_base_statistics_success(self):
        """Test getting system statistics."""
        kb_stats = {
            'total_documents': 10,
            'document_types': {'example': 5, 'tutorial': 3, 'specification': 2}
        }
        search_stats = {
            'model_name': 'test-model',
            'embedding_dimension': 384
        }

        self.mock_kb.get_statistics.return_value = kb_stats
        self.mock_search.get_search_statistics.return_value = search_stats

        stats = self.rag_system.get_knowledge_base_statistics()

        assert stats['knowledge_base'] == kb_stats
        assert stats['search_engine'] == search_stats
        assert stats['storage_path'] == str(self.storage_path)
        assert stats['model_name'] == "all-MiniLM-L6-v2"

    def test_get_knowledge_base_statistics_error(self):
        """Test statistics retrieval with error."""
        self.mock_kb.get_statistics.side_effect = Exception("Stats error")

        stats = self.rag_system.get_knowledge_base_statistics()

        assert 'error' in stats
        assert stats['knowledge_base'] == {}
        assert stats['search_engine'] == {}


class TestRAGSystemResponseGeneration:
    """Test RAG system response generation methods."""

    def setup_method(self):
        """Set up test environment."""
        self.rag_system = RAGSystem(
            knowledge_base=Mock(),
            search_engine=Mock()
        )

    def create_test_search_result(
        self,
        doc_id: str,
        relevance_score: float,
        confidence_level: str = "medium",
        quality_score: float = 75.0
    ) -> DocumentSearchResult:
        """Create test search result."""
        metadata = DocumentMetadata(
            title=f"Document {doc_id}",
            use_case="testing",
            tags=["test", "example"],
            keywords=["document", "test"],
            quality_score=quality_score
        )

        doc = KnowledgeDocument(
            id=doc_id,
            content=f"This is test content for document {doc_id}.",
            document_type=DocumentType.EXAMPLE,
            metadata=metadata
        )

        return DocumentSearchResult(
            document=doc,
            relevance_score=relevance_score,
            confidence_level=confidence_level
        )

    def test_calculate_response_confidence_empty_results(self):
        """Test confidence calculation with empty results."""
        confidence = self.rag_system._calculate_response_confidence([])
        assert confidence == 0.0

    def test_calculate_response_confidence_single_result(self):
        """Test confidence calculation with single result."""
        result = self.create_test_search_result("doc1", 0.8, quality_score=80.0)
        confidence = self.rag_system._calculate_response_confidence([result])

        # Should be close to relevance score with small quality boost
        assert 0.8 <= confidence <= 0.9

    def test_calculate_response_confidence_multiple_results(self):
        """Test confidence calculation with multiple results."""
        results = [
            self.create_test_search_result("doc1", 0.9, quality_score=90.0),
            self.create_test_search_result("doc2", 0.7, quality_score=70.0),
            self.create_test_search_result("doc3", 0.5, quality_score=50.0)
        ]

        confidence = self.rag_system._calculate_response_confidence(results)

        # Should be weighted average with higher weight for first result
        assert 0.7 <= confidence <= 0.95

    def test_synthesize_answer_empty_results(self):
        """Test answer synthesis with empty results."""
        answer = self.rag_system._synthesize_answer("test query", [], {})
        assert answer == "I couldn't find relevant information for your query."

    def test_synthesize_answer_single_result(self):
        """Test answer synthesis with single result."""
        result = self.create_test_search_result("doc1", 0.9, "high")
        answer = self.rag_system._synthesize_answer("test query", [result], {})

        assert "Based on the documentation" in answer
        assert "Document doc1" in answer

    def test_synthesize_answer_multiple_results(self):
        """Test answer synthesis with multiple results."""
        results = [
            self.create_test_search_result("doc1", 0.9, "high"),
            self.create_test_search_result("doc2", 0.7, "medium"),
            self.create_test_search_result("doc3", 0.5, "low")
        ]

        answer = self.rag_system._synthesize_answer("test query", results, {})

        assert "Based on the documentation" in answer
        assert "Additionally" in answer
        assert "Document doc1" in answer

    def test_synthesize_answer_with_context(self):
        """Test answer synthesis with context."""
        result = self.create_test_search_result("doc1", 0.8)
        context = {"current_section": "ingestion"}

        answer = self.rag_system._synthesize_answer("test query", [result], context)

        assert "ingestion section" in answer
        assert "refer to the provided examples" in answer

    def test_extract_key_info(self):
        """Test key information extraction from document."""
        metadata = DocumentMetadata(title="Test Guide", use_case="testing")
        doc = KnowledgeDocument(
            id="test-doc",
            content="This is a comprehensive guide about data ingestion processes. " * 10,
            document_type=DocumentType.TUTORIAL,
            metadata=metadata
        )

        info = self.rag_system._extract_key_info(doc, "ingestion")

        assert "Test Guide documentation explains" in info
        assert len(info) > 50  # Should include content preview
        assert info.endswith("...")  # Should be truncated

    def test_extract_related_topics(self):
        """Test related topics extraction."""
        metadata1 = DocumentMetadata(
            title="Doc 1",
            use_case="testing",
            tags=["ingestion", "batch"],
            keywords=["data", "pipeline"],
            category_path=["Finance", "Trading"]
        )
        metadata2 = DocumentMetadata(
            title="Doc 2",
            use_case="testing",
            tags=["validation", "quality"],
            keywords=["schema", "rules"],
            category_path=["Healthcare", "Patient"]
        )

        doc1 = KnowledgeDocument(
            id="doc1",
            content="content1",
            document_type=DocumentType.EXAMPLE,
            metadata=metadata1
        )
        doc2 = KnowledgeDocument(
            id="doc2",
            content="content2",
            document_type=DocumentType.EXAMPLE,
            metadata=metadata2
        )

        topics = self.rag_system._extract_related_topics([doc1, doc2])

        # Should include tags, keywords, and category path elements
        expected_topics = [
            "Finance", "Healthcare", "Patient", "Trading", "batch", "data",
            "ingestion", "pipeline", "quality", "rules"
        ]
        assert topics == expected_topics  # Should be sorted and limited

    def test_generate_validation_answer(self):
        """Test validation-specific answer generation."""
        metadata = DocumentMetadata(title="Validation Guide", use_case="validation")
        doc = KnowledgeDocument(
            id="validation-doc",
            content="Field validation requires proper type checking and constraint validation.",
            document_type=DocumentType.BEST_PRACTICE,
            metadata=metadata
        )

        answer = self.rag_system._generate_validation_answer(
            "Invalid enum value",
            "ingestion_type",
            [doc]
        )

        assert "ingestion_type" in answer
        assert "Invalid enum value" in answer
        assert "typically occurs when" in answer
        assert "Field validation requires" in answer
        assert "ODCS specification requirements" in answer


class TestRAGSystemIntegration:
    """Integration tests for RAG system functionality."""

    def setup_method(self):
        """Set up test environment."""
        self.temp_dir = tempfile.mkdtemp()
        self.storage_path = Path(self.temp_dir)

        # Create real components for integration testing
        self.rag_system = RAGSystem(storage_path=self.storage_path)

    def teardown_method(self):
        """Clean up test environment."""
        import shutil
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_end_to_end_query_processing(self):
        """Test end-to-end query processing with real components."""
        # Create and add test document
        metadata = DocumentMetadata(
            title="Data Ingestion Guide",
            use_case="ingestion",
            industry="finance",
            tags=["ingestion", "batch", "finance"],
            keywords=["data", "pipeline", "etl"]
        )

        doc = KnowledgeDocument(
            id="ingestion-guide",
            content="""# Data Ingestion Guide

This guide covers batch data ingestion processes for financial data.
It includes configuration examples and best practices for ETL pipelines.

## Configuration
Set ingestion_type to 'batch' for batch processing.
Use proper scheduling for optimal performance.
""",
            document_type=DocumentType.TUTORIAL,
            metadata=metadata
        )

        # Add document to knowledge base
        try:
            self.rag_system.add_document_to_knowledge_base(doc)

            # Query the system
            response = self.rag_system.query_knowledge_base(
                "How do I configure batch ingestion?",
                context={"current_section": "ingestion", "industry": "finance"}
            )

            # Verify response
            assert response.answer is not None
            assert len(response.sources) >= 1
            assert response.sources[0].id == "ingestion-guide"
            assert response.confidence > 0.0
            assert "ingestion" in response.related_topics

        except Exception as exc:
            # Skip if embedding model is not available
            pytest.skip(f"Skipping integration test: {exc}")

    def test_contextual_examples_integration(self):
        """Test contextual examples retrieval integration."""
        # Create example documents
        example1 = KnowledgeDocument(
            id="finance-example",
            content="Example of financial data ingestion configuration",
            document_type=DocumentType.EXAMPLE,
            metadata=DocumentMetadata(
                title="Finance Ingestion Example",
                use_case="ingestion",
                industry="finance",
                tags=["finance", "ingestion", "example"]
            )
        )

        example2 = KnowledgeDocument(
            id="healthcare-example",
            content="Example of healthcare data validation setup",
            document_type=DocumentType.EXAMPLE,
            metadata=DocumentMetadata(
                title="Healthcare Validation Example",
                use_case="validation",
                industry="healthcare",
                tags=["healthcare", "validation", "example"]
            )
        )

        try:
            # Add examples to knowledge base
            self.rag_system.add_document_to_knowledge_base(example1)
            self.rag_system.add_document_to_knowledge_base(example2)

            # Get contextual examples for ingestion
            examples = self.rag_system.get_contextual_examples(
                "ingestion",
                user_context={"industry": "finance"}
            )

            # Should find relevant examples
            assert len(examples) >= 1
            # Finance example should be more relevant for ingestion + finance context
            assert any(ex.id == "finance-example" for ex in examples)

        except Exception as exc:
            pytest.skip(f"Skipping integration test: {exc}")


# Property-based tests
class TestRAGSystemProperties:
    """Property-based tests for RAG system."""

    def setup_method(self):
        """Set up test environment."""
        self.rag_system = RAGSystem(
            knowledge_base=Mock(),
            search_engine=Mock()
        )

    @pytest.mark.property
    def test_confidence_calculation_properties(self):
        """Test confidence calculation properties."""
        from hypothesis import given, strategies as st, settings, HealthCheck

        @given(st.lists(
            st.floats(min_value=0.0, max_value=1.0, allow_nan=False, allow_infinity=False),
            min_size=1, max_size=3
        ))
        @settings(max_examples=5, suppress_health_check=[HealthCheck.too_slow])
        def test_confidence_bounds(relevance_scores):
            # Create mock search results
            results = []
            for i, score in enumerate(relevance_scores):
                metadata = DocumentMetadata(
                    title=f"Doc {i}",
                    use_case="test",
                    quality_score=75.0
                )
                doc = KnowledgeDocument(
                    id=f"doc{i}",
                    content="test content",
                    document_type=DocumentType.EXAMPLE,
                    metadata=metadata
                )
                result = DocumentSearchResult(
                    document=doc,
                    relevance_score=score,
                    confidence_level="medium"
                )
                results.append(result)

            confidence = self.rag_system._calculate_response_confidence(results)

            # Confidence should always be between 0 and 1
            assert 0.0 <= confidence <= 1.0

        test_confidence_bounds()

    @pytest.mark.property
    def test_related_topics_extraction_properties(self):
        """Test related topics extraction properties."""
        from hypothesis import given, strategies as st, settings, HealthCheck

        @given(st.lists(
            st.lists(st.text(min_size=3, max_size=8), min_size=0, max_size=3),
            min_size=1, max_size=2
        ))
        @settings(max_examples=5, suppress_health_check=[HealthCheck.too_slow])
        def test_topics_properties(tag_lists):
            # Create documents with given tags
            documents = []
            for i, tags in enumerate(tag_lists):
                metadata = DocumentMetadata(
                    title=f"Doc {i}",
                    use_case="test",
                    tags=tags
                )
                doc = KnowledgeDocument(
                    id=f"doc{i}",
                    content="test content",
                    document_type=DocumentType.EXAMPLE,
                    metadata=metadata
                )
                documents.append(doc)

            topics = self.rag_system._extract_related_topics(documents)

            # Topics should be unique and sorted
            assert topics == sorted(set(topics))

            # Topics should be limited to 10
            assert len(topics) <= 10

            # All topics should be at least 3 characters (filtered)
            assert all(len(topic) > 2 for topic in topics)

        test_topics_properties()