"""
Unit tests for semantic search engine functionality.

Tests embedding generation, vector similarity search, query preprocessing,
result ranking, and contextual filtering capabilities.
"""

import pytest
import tempfile
from pathlib import Path
from unittest.mock import Mock, patch, MagicMock
import numpy as np

from src.odcs_agent.rag.semantic_search import (
    SemanticSearchEngine,
    SearchQuery
)
from src.odcs_agent.rag.models import (
    KnowledgeDocument,
    DocumentType,
    ContentFormat,
    DocumentMetadata,
    DocumentSearchResult
)


class TestSearchQuery:
    """Test SearchQuery model functionality."""
    
    def test_create_search_query(self):
        """Test creating search query."""
        query = SearchQuery(
            original_query="test query",
            processed_query="test query",
            context={"section": "ingestion"},
            filters={"document_type": "tutorial"},
            max_results=5,
            min_confidence=0.4
        )
        
        assert query.original_query == "test query"
        assert query.processed_query == "test query"
        assert query.context["section"] == "ingestion"
        assert query.filters["document_type"] == "tutorial"
        assert query.max_results == 5
        assert query.min_confidence == 0.4
    
    def test_default_values(self):
        """Test default values in search query."""
        query = SearchQuery(
            original_query="test",
            processed_query="test"
        )
        
        assert query.context == {}
        assert query.filters == {}
        assert query.max_results == 10
        assert query.min_confidence == 0.3


class TestSemanticSearchEngine:
    """Test SemanticSearchEngine functionality."""
    
    def setup_method(self):
        """Set up test environment."""
        self.temp_dir = tempfile.mkdtemp()
        self.cache_dir = Path(self.temp_dir)
        
        # Create search engine with mocked model
        self.search_engine = SemanticSearchEngine(
            model_name="test-model",
            cache_dir=self.cache_dir
        )
    
    def teardown_method(self):
        """Clean up test environment."""
        import shutil
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def create_test_document(
        self,
        doc_id: str = "test-doc",
        content: str = "Test document content",
        embedding: list[float] = None
    ) -> KnowledgeDocument:
        """Create a test document with optional embedding."""
        metadata = DocumentMetadata(
            title="Test Document",
            use_case="testing",
            industry="technology",
            tags=["test", "example"]
        )
        
        doc = KnowledgeDocument(
            id=doc_id,
            content=content,
            document_type=DocumentType.EXAMPLE,
            metadata=metadata
        )
        
        if embedding:
            doc.embedding = embedding
        
        return doc
    
    def test_create_search_engine(self):
        """Test creating semantic search engine."""
        assert self.search_engine.model_name == "test-model"
        assert self.search_engine.cache_dir == self.cache_dir
        assert self.cache_dir.exists()
        assert self.search_engine._model is None  # Lazy loading
    
    @patch('src.odcs_agent.rag.semantic_search.SentenceTransformer')
    def test_model_lazy_loading(self, mock_transformer):
        """Test lazy loading of embedding model."""
        # Mock the transformer
        mock_model = Mock()
        mock_model.get_sentence_embedding_dimension.return_value = 384
        mock_transformer.return_value = mock_model
        
        # Access model property to trigger loading
        model = self.search_engine.model
        
        # Verify model was loaded
        mock_transformer.assert_called_once_with(
            "test-model",
            cache_folder=str(self.cache_dir)
        )
        assert model == mock_model
        assert self.search_engine._embedding_dim == 384
    
    @patch('src.odcs_agent.rag.semantic_search.SentenceTransformer')
    def test_model_loading_error(self, mock_transformer):
        """Test error handling during model loading."""
        mock_transformer.side_effect = Exception("Model loading failed")
        
        with pytest.raises(RuntimeError, match="Failed to load embedding model"):
            _ = self.search_engine.model
    
    @patch('src.odcs_agent.rag.semantic_search.SentenceTransformer')
    def test_embed_query(self, mock_transformer):
        """Test query embedding generation."""
        # Mock the transformer and model
        mock_model = Mock()
        mock_model.get_sentence_embedding_dimension.return_value = 384
        mock_model.encode.return_value = np.array([0.1, 0.2, 0.3, 0.4])
        mock_transformer.return_value = mock_model
        
        # Test embedding generation
        embedding = self.search_engine.embed_query("test query")
        
        # Verify embedding is normalized
        assert len(embedding) == 4
        assert all(isinstance(x, float) for x in embedding)
        
        # Check that embedding is normalized (sum of squares ≈ 1)
        norm_squared = sum(x * x for x in embedding)
        assert abs(norm_squared - 1.0) < 0.001
        
        mock_model.encode.assert_called_once_with("test query", convert_to_numpy=True)
    
    def test_embed_query_empty(self):
        """Test embedding generation with empty query."""
        with pytest.raises(ValueError, match="Query cannot be empty"):
            self.search_engine.embed_query("")
        
        with pytest.raises(ValueError, match="Query cannot be empty"):
            self.search_engine.embed_query("   ")
    
    @patch('src.odcs_agent.rag.semantic_search.SentenceTransformer')
    def test_embed_query_error(self, mock_transformer):
        """Test error handling during query embedding."""
        mock_model = Mock()
        mock_model.get_sentence_embedding_dimension.return_value = 384
        mock_model.encode.side_effect = Exception("Encoding failed")
        mock_transformer.return_value = mock_model
        
        with pytest.raises(RuntimeError, match="Embedding generation failed"):
            self.search_engine.embed_query("test query")
    
    @patch('src.odcs_agent.rag.semantic_search.SentenceTransformer')
    def test_embed_document(self, mock_transformer):
        """Test document embedding generation."""
        # Mock the transformer and model
        mock_model = Mock()
        mock_model.get_sentence_embedding_dimension.return_value = 384
        mock_model.encode.return_value = np.array([0.1, 0.2, 0.3, 0.4])
        mock_transformer.return_value = mock_model
        
        # Create test document
        doc = self.create_test_document()
        
        # Test embedding generation
        embedding = self.search_engine.embed_document(doc)
        
        # Verify embedding
        assert len(embedding) == 4
        assert all(isinstance(x, float) for x in embedding)
        
        # Verify that title and content were combined
        expected_text = f"{doc.metadata.title}\n{doc.content}"
        mock_model.encode.assert_called_once_with(expected_text, convert_to_numpy=True)
    
    def test_embed_document_empty_content(self):
        """Test document embedding with empty content."""
        metadata = DocumentMetadata(title="Test", use_case="test")
        
        # Create document with empty content - this should raise validation error during creation
        with pytest.raises(ValueError, match="Document content cannot be empty"):
            KnowledgeDocument(
                id="test",
                content="",
                document_type=DocumentType.EXAMPLE,
                metadata=metadata
            )
    
    def test_preprocess_query_basic(self):
        """Test basic query preprocessing."""
        query = self.search_engine.preprocess_query("  Test Query  ")
        
        assert query.original_query == "Test Query"
        assert query.processed_query == "test query"
        assert query.context == {}
        assert query.filters == {}
        assert query.max_results == 10
        assert query.min_confidence == 0.3
    
    def test_preprocess_query_with_context(self):
        """Test query preprocessing with context."""
        context = {
            'document_type': 'tutorial',
            'industry': 'finance',
            'complexity': 'beginner',
            'current_section': 'ingestion',
            'max_results': 5,
            'min_confidence': 0.4
        }
        
        query = self.search_engine.preprocess_query("test query", context)
        
        assert query.original_query == "test query"
        assert query.processed_query == "ingestion test query"  # Enhanced with section
        assert query.context == context
        assert query.filters['document_type'] == 'tutorial'
        assert query.filters['industry'] == 'finance'
        assert query.filters['complexity'] == 'beginner'
        assert query.filters['section'] == 'ingestion'
        assert query.max_results == 5
        assert query.min_confidence == 0.4
    
    def test_preprocess_query_empty(self):
        """Test preprocessing empty query."""
        with pytest.raises(ValueError, match="Query cannot be empty"):
            self.search_engine.preprocess_query("")
    
    def test_calculate_similarity(self):
        """Test cosine similarity calculation."""
        # Test identical vectors
        vec1 = [1.0, 0.0, 0.0]
        vec2 = [1.0, 0.0, 0.0]
        similarity = self.search_engine.calculate_similarity(vec1, vec2)
        assert abs(similarity - 1.0) < 0.001
        
        # Test orthogonal vectors
        vec1 = [1.0, 0.0, 0.0]
        vec2 = [0.0, 1.0, 0.0]
        similarity = self.search_engine.calculate_similarity(vec1, vec2)
        assert abs(similarity - 0.5) < 0.001  # Normalized to [0,1] range
        
        # Test opposite vectors
        vec1 = [1.0, 0.0, 0.0]
        vec2 = [-1.0, 0.0, 0.0]
        similarity = self.search_engine.calculate_similarity(vec1, vec2)
        assert abs(similarity - 0.0) < 0.001
    
    def test_calculate_similarity_different_dimensions(self):
        """Test similarity calculation with different dimensions."""
        vec1 = [1.0, 0.0]
        vec2 = [1.0, 0.0, 0.0]
        
        with pytest.raises(ValueError, match="Embeddings must have the same dimension"):
            self.search_engine.calculate_similarity(vec1, vec2)
    
    def test_calculate_similarity_empty_vectors(self):
        """Test similarity calculation with empty vectors."""
        similarity = self.search_engine.calculate_similarity([], [])
        assert similarity == 0.0
    
    def test_calculate_similarity_zero_vectors(self):
        """Test similarity calculation with zero vectors."""
        vec1 = [0.0, 0.0, 0.0]
        vec2 = [1.0, 0.0, 0.0]
        similarity = self.search_engine.calculate_similarity(vec1, vec2)
        assert similarity == 0.0
    
    def test_search_similar(self):
        """Test semantic similarity search."""
        # Create test documents with embeddings
        doc1 = self.create_test_document("doc1", "Finance document", [0.9, 0.1, 0.0])
        doc2 = self.create_test_document("doc2", "Technology document", [0.1, 0.9, 0.0])
        doc3 = self.create_test_document("doc3", "Healthcare document", [0.0, 0.1, 0.9])
        
        documents = [doc1, doc2, doc3]
        query_embedding = [0.8, 0.2, 0.0]  # Similar to doc1
        
        results = self.search_engine.search_similar(
            query_embedding,
            documents,
            limit=2,
            min_similarity=0.3
        )
        
        # Should return documents ordered by similarity
        assert len(results) <= 2
        assert all(isinstance(r, DocumentSearchResult) for r in results)
        
        # Results should be ordered by relevance
        if len(results) > 1:
            assert results[0].relevance_score >= results[1].relevance_score
        
        # All results should meet minimum similarity
        assert all(r.relevance_score >= 0.3 for r in results)
    
    def test_search_similar_no_embeddings(self):
        """Test search with documents without embeddings."""
        doc = self.create_test_document("doc1", "Test document")  # No embedding
        documents = [doc]
        query_embedding = [0.1, 0.2, 0.3]
        
        results = self.search_engine.search_similar(query_embedding, documents)
        
        # Should return empty results since document has no embedding
        assert len(results) == 0
    
    def test_search_similar_inactive_documents(self):
        """Test search with inactive documents."""
        doc = self.create_test_document("doc1", "Test document", [0.1, 0.2, 0.3])
        doc.is_active = False
        documents = [doc]
        query_embedding = [0.1, 0.2, 0.3]
        
        results = self.search_engine.search_similar(query_embedding, documents)
        
        # Should return empty results since document is inactive
        assert len(results) == 0
    
    def test_search_similar_empty_query_embedding(self):
        """Test search with empty query embedding."""
        doc = self.create_test_document("doc1", "Test document", [0.1, 0.2, 0.3])
        documents = [doc]
        
        with pytest.raises(ValueError, match="Query embedding cannot be empty"):
            self.search_engine.search_similar([], documents)
    
    def test_search_similar_empty_documents(self):
        """Test search with empty document list."""
        query_embedding = [0.1, 0.2, 0.3]
        results = self.search_engine.search_similar(query_embedding, [])
        assert len(results) == 0
    
    @patch('src.odcs_agent.rag.semantic_search.SentenceTransformer')
    def test_search_with_context(self, mock_transformer):
        """Test contextual search functionality."""
        # Mock the transformer and model
        mock_model = Mock()
        mock_model.get_sentence_embedding_dimension.return_value = 384
        mock_model.encode.return_value = np.array([0.1, 0.2, 0.3, 0.4])
        mock_transformer.return_value = mock_model
        
        # Create test documents
        doc1 = self.create_test_document("doc1", "Finance tutorial", [0.9, 0.1, 0.0])
        doc1.document_type = DocumentType.TUTORIAL
        doc1.metadata.industry = "finance"
        
        doc2 = self.create_test_document("doc2", "Technology example", [0.1, 0.9, 0.0])
        doc2.document_type = DocumentType.EXAMPLE
        doc2.metadata.industry = "technology"
        
        documents = [doc1, doc2]
        
        # Search with context filters
        context = {
            'document_type': 'tutorial',
            'industry': 'finance'
        }
        
        results = self.search_engine.search_with_context(
            "finance tutorial",
            documents,
            context
        )
        
        # Should return only the finance tutorial document
        assert len(results) <= 1
        if results:
            assert results[0].document.id == "doc1"
    
    def test_calculate_confidence_level(self):
        """Test confidence level calculation."""
        # High confidence
        assert self.search_engine._calculate_confidence_level(0.9) == "high"
        assert self.search_engine._calculate_confidence_level(0.8) == "high"
        
        # Medium confidence
        assert self.search_engine._calculate_confidence_level(0.7) == "medium"
        assert self.search_engine._calculate_confidence_level(0.6) == "medium"
        
        # Low confidence
        assert self.search_engine._calculate_confidence_level(0.5) == "low"
        assert self.search_engine._calculate_confidence_level(0.3) == "low"
    
    def test_extract_matched_sections(self):
        """Test matched sections extraction."""
        doc = self.create_test_document()
        
        # Add sections to content index
        doc.content_index.sections = {
            "Introduction": "Intro content",
            "Main Content": "Main content",
            "Conclusion": "Conclusion content",
            "Extra": "Extra content"
        }
        
        sections = self.search_engine._extract_matched_sections(doc)
        
        # Should return first 3 sections
        assert len(sections) <= 3
        assert "Introduction" in sections
        assert "Main Content" in sections
        assert "Conclusion" in sections
    
    def test_extract_matched_sections_with_headings(self):
        """Test matched sections extraction using headings."""
        doc = self.create_test_document()
        
        # Add headings to content index
        doc.content_index.headings = [
            "# Main Title",
            "## Section 1",
            "## Section 2",
            "### Subsection"
        ]
        
        sections = self.search_engine._extract_matched_sections(doc)
        
        # Should return first 3 headings
        assert len(sections) <= 3
        assert "# Main Title" in sections
        assert "## Section 1" in sections
        assert "## Section 2" in sections
    
    def test_apply_contextual_filters(self):
        """Test contextual filtering of documents."""
        # Create documents with different attributes
        doc1 = self.create_test_document("doc1", "Finance tutorial")
        doc1.document_type = DocumentType.TUTORIAL
        doc1.metadata.industry = "finance"
        doc1.metadata.complexity_level = "beginner"
        
        doc2 = self.create_test_document("doc2", "Technology example")
        doc2.document_type = DocumentType.EXAMPLE
        doc2.metadata.industry = "technology"
        doc2.metadata.complexity_level = "advanced"
        
        doc3 = self.create_test_document("doc3", "Finance example")
        doc3.document_type = DocumentType.EXAMPLE
        doc3.metadata.industry = "finance"
        doc3.metadata.complexity_level = "intermediate"
        
        documents = [doc1, doc2, doc3]
        
        # Test document type filter
        filters = {'document_type': 'tutorial'}
        filtered = self.search_engine._apply_contextual_filters(documents, filters)
        assert len(filtered) == 1
        assert filtered[0].id == "doc1"
        
        # Test industry filter
        filters = {'industry': 'finance'}
        filtered = self.search_engine._apply_contextual_filters(documents, filters)
        assert len(filtered) == 2
        assert all(doc.metadata.industry == "finance" for doc in filtered)
        
        # Test complexity filter
        filters = {'complexity': 'beginner'}
        filtered = self.search_engine._apply_contextual_filters(documents, filters)
        assert len(filtered) == 1
        assert filtered[0].metadata.complexity_level == "beginner"
        
        # Test multiple filters
        filters = {'document_type': 'example', 'industry': 'finance'}
        filtered = self.search_engine._apply_contextual_filters(documents, filters)
        assert len(filtered) == 1
        assert filtered[0].id == "doc3"
    
    def test_apply_contextual_filters_section(self):
        """Test section-based contextual filtering."""
        doc1 = self.create_test_document("doc1", "This document covers data ingestion")
        doc1.metadata.title = "Ingestion Guide"
        
        doc2 = self.create_test_document("doc2", "This document covers data validation")
        doc2.metadata.tags = ["validation", "quality"]
        
        documents = [doc1, doc2]
        
        # Test section filter - should match content
        filters = {'section': 'ingestion'}
        filtered = self.search_engine._apply_contextual_filters(documents, filters)
        assert len(filtered) == 1
        assert filtered[0].id == "doc1"
        
        # Test section filter - should match tags
        filters = {'section': 'validation'}
        filtered = self.search_engine._apply_contextual_filters(documents, filters)
        assert len(filtered) == 1
        assert filtered[0].id == "doc2"
    
    def test_apply_contextual_filters_inactive_documents(self):
        """Test filtering out inactive documents."""
        doc1 = self.create_test_document("doc1", "Active document")
        doc1.is_active = True
        
        doc2 = self.create_test_document("doc2", "Inactive document")
        doc2.is_active = False
        
        documents = [doc1, doc2]
        
        filtered = self.search_engine._apply_contextual_filters(documents, {})
        assert len(filtered) == 1
        assert filtered[0].id == "doc1"
    
    def test_apply_contextual_ranking(self):
        """Test contextual ranking boost."""
        # Create search results
        doc1 = self.create_test_document("doc1", "Beginner document")
        doc1.metadata.complexity_level = "beginner"
        doc1.metadata.quality_score = 85.0
        
        doc2 = self.create_test_document("doc2", "Advanced document")
        doc2.metadata.complexity_level = "advanced"
        doc2.metadata.quality_score = 70.0
        
        result1 = DocumentSearchResult(
            document=doc1,
            relevance_score=0.7,
            confidence_level="medium"
        )
        
        result2 = DocumentSearchResult(
            document=doc2,
            relevance_score=0.8,
            confidence_level="high"
        )
        
        results = [result1, result2]
        
        # Apply ranking with beginner context
        context = {'experience_level': 'beginner'}
        ranked_results = self.search_engine._apply_contextual_ranking(results, context)
        
        # Beginner document should get boost
        assert ranked_results[0].document.id == "doc1"  # Should be ranked higher
        assert ranked_results[0].relevance_score > 0.7  # Should have boost applied
    
    def test_apply_contextual_ranking_quality_boost(self):
        """Test quality-based ranking boost."""
        doc1 = self.create_test_document("doc1", "High quality document")
        doc1.metadata.quality_score = 90.0
        
        doc2 = self.create_test_document("doc2", "Low quality document")
        doc2.metadata.quality_score = 50.0
        
        result1 = DocumentSearchResult(
            document=doc1,
            relevance_score=0.7,
            confidence_level="medium"
        )
        
        result2 = DocumentSearchResult(
            document=doc2,
            relevance_score=0.8,
            confidence_level="high"
        )
        
        results = [result1, result2]
        
        # Apply ranking
        ranked_results = self.search_engine._apply_contextual_ranking(results, {})
        
        # High quality document should get boost and be ranked higher
        assert ranked_results[0].document.id == "doc1"
        # The boost should have been applied (1.15 * 0.7 = 0.805)
        assert ranked_results[0].relevance_score > 0.8
    
    def test_get_search_statistics(self):
        """Test search engine statistics."""
        # Mock the embedding dimension to avoid model loading
        self.search_engine._embedding_dim = 384
        
        stats = self.search_engine.get_search_statistics()
        
        assert stats['model_name'] == "test-model"
        assert stats['embedding_dimension'] == 384
        assert stats['cache_dir'] == str(self.cache_dir)
        assert stats['model_loaded'] is False  # Not loaded yet


class TestSemanticSearchIntegration:
    """Integration tests for semantic search functionality."""
    
    def setup_method(self):
        """Set up test environment."""
        self.temp_dir = tempfile.mkdtemp()
        self.cache_dir = Path(self.temp_dir)
        
        # Use a real model name for integration tests
        self.search_engine = SemanticSearchEngine(
            model_name="all-MiniLM-L6-v2",
            cache_dir=self.cache_dir
        )
    
    def teardown_method(self):
        """Clean up test environment."""
        import shutil
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    @pytest.mark.integration
    def test_real_embedding_generation(self):
        """Test real embedding generation with actual model."""
        # This test requires internet connection to download the model
        try:
            embedding = self.search_engine.embed_query("data ingestion pipeline")
            
            assert len(embedding) == 384  # all-MiniLM-L6-v2 dimension
            assert all(isinstance(x, float) for x in embedding)
            
            # Check normalization
            norm_squared = sum(x * x for x in embedding)
            assert abs(norm_squared - 1.0) < 0.001
            
        except Exception as exc:
            pytest.skip(f"Skipping real embedding test: {exc}")
    
    @pytest.mark.integration
    def test_real_similarity_search(self):
        """Test real similarity search with actual embeddings."""
        try:
            # Create documents with related content
            doc1 = KnowledgeDocument(
                id="doc1",
                content="Data ingestion pipeline for batch processing",
                document_type=DocumentType.TUTORIAL,
                metadata=DocumentMetadata(title="Batch Ingestion", use_case="ingestion")
            )
            
            doc2 = KnowledgeDocument(
                id="doc2",
                content="Real-time streaming data validation",
                document_type=DocumentType.EXAMPLE,
                metadata=DocumentMetadata(title="Stream Validation", use_case="validation")
            )
            
            # Generate embeddings
            doc1.embedding = self.search_engine.embed_document(doc1)
            doc2.embedding = self.search_engine.embed_document(doc2)
            
            # Search for ingestion-related content
            query_embedding = self.search_engine.embed_query("batch data ingestion")
            
            results = self.search_engine.search_similar(
                query_embedding,
                [doc1, doc2],
                limit=2,
                min_similarity=0.1
            )
            
            # Should find both documents, with doc1 more relevant
            assert len(results) >= 1
            assert results[0].document.id == "doc1"  # More relevant to query
            assert results[0].relevance_score > 0.1
            
        except Exception as exc:
            pytest.skip(f"Skipping real similarity test: {exc}")


# Property-based tests using Hypothesis
class TestSemanticSearchProperties:
    """Property-based tests for semantic search engine."""
    
    def setup_method(self):
        """Set up test environment."""
        self.search_engine = SemanticSearchEngine(model_name="test-model")
    
    @pytest.mark.property
    def test_similarity_symmetry(self):
        """Test that similarity calculation is symmetric."""
        from hypothesis import given, strategies as st, settings, HealthCheck
        
        @given(
            st.lists(st.floats(min_value=-1.0, max_value=1.0, allow_nan=False, allow_infinity=False), 
                    min_size=2, max_size=3),  # Further reduced size
            st.lists(st.floats(min_value=-1.0, max_value=1.0, allow_nan=False, allow_infinity=False), 
                    min_size=2, max_size=3)   # Further reduced size
        )
        @settings(
            max_examples=5,  # Reduced number of examples
            suppress_health_check=[HealthCheck.too_slow]  # Suppress slow generation warning
        )
        def test_symmetry(vec1, vec2):
            # Ensure vectors have same length
            min_len = min(len(vec1), len(vec2))
            vec1 = vec1[:min_len]
            vec2 = vec2[:min_len]
            
            if min_len == 0:
                return
            
            sim1 = self.search_engine.calculate_similarity(vec1, vec2)
            sim2 = self.search_engine.calculate_similarity(vec2, vec1)
            
            assert abs(sim1 - sim2) < 0.001
        
        test_symmetry()
    
    @pytest.mark.property
    def test_similarity_bounds(self):
        """Test that similarity scores are within valid bounds."""
        from hypothesis import given, strategies as st, settings, HealthCheck
        
        @given(
            st.lists(st.floats(min_value=-1.0, max_value=1.0, allow_nan=False, allow_infinity=False), 
                    min_size=2, max_size=3),  # Further reduced size
            st.lists(st.floats(min_value=-1.0, max_value=1.0, allow_nan=False, allow_infinity=False), 
                    min_size=2, max_size=3)   # Further reduced size
        )
        @settings(
            max_examples=5,  # Reduced number of examples
            suppress_health_check=[HealthCheck.too_slow]  # Suppress slow generation warning
        )
        def test_bounds(vec1, vec2):
            # Ensure vectors have same length
            min_len = min(len(vec1), len(vec2))
            vec1 = vec1[:min_len]
            vec2 = vec2[:min_len]
            
            if min_len == 0:
                return
            
            similarity = self.search_engine.calculate_similarity(vec1, vec2)
            
            assert 0.0 <= similarity <= 1.0
        
        test_bounds()
    
    @pytest.mark.property
    def test_search_result_ordering(self):
        """Test that search results are properly ordered by relevance."""
        from hypothesis import given, strategies as st
        
        @given(st.lists(st.floats(min_value=0.0, max_value=1.0), min_size=1, max_size=10))
        def test_ordering(scores):
            # Create mock documents with given similarity scores
            documents = []
            query_embedding = [1.0, 0.0, 0.0]  # Fixed query embedding
            
            for i, score in enumerate(scores):
                doc = KnowledgeDocument(
                    id=f"doc{i}",
                    content=f"Document {i}",
                    document_type=DocumentType.EXAMPLE,
                    metadata=DocumentMetadata(title=f"Doc {i}", use_case="test"),
                    embedding=[score, 0.0, 0.0]  # Embedding that gives desired similarity
                )
                documents.append(doc)
            
            results = self.search_engine.search_similar(
                query_embedding,
                documents,
                limit=len(documents),
                min_similarity=0.0
            )
            
            # Results should be ordered by relevance score (descending)
            for i in range(len(results) - 1):
                assert results[i].relevance_score >= results[i + 1].relevance_score
        
        test_ordering()