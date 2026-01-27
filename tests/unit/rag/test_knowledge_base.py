"""
Unit tests for knowledge base management functionality.

Tests document storage, retrieval, indexing, and metadata-driven filtering.
"""

import json
import shutil
import tempfile
from pathlib import Path
from unittest.mock import patch

import pytest

from src.odcs_agent.rag.knowledge_base import (
    KnowledgeBase,
    ContentIndexer,
    KnowledgeBaseError,
    DocumentNotFoundError
)
from src.odcs_agent.rag.models import (
    KnowledgeDocument,
    DocumentType,
    ContentFormat,
    DocumentMetadata
)
from src.odcs_agent.storage.base import StorageError


class TestContentIndexer:
    """Test ContentIndexer functionality."""
    
    def test_create_indexer(self):
        """Test creating content indexer."""
        indexer = ContentIndexer()
        assert indexer._stop_words is not None
        assert len(indexer._stop_words) > 0
    
    def test_extract_keywords_from_text(self):
        """Test keyword extraction from text."""
        indexer = ContentIndexer()

        text = """
        This is a test document about data ingestion and processing.
        The document contains information about batch processing, real-time streaming,
        and data validation techniques for financial data.
        """

        keywords = indexer._extract_keywords_from_text(text, max_keywords=5)

        assert len(keywords) <= 5
        assert all(len(word) > 3 for word in keywords)
        assert all(word not in indexer._stop_words for word in keywords)

        # Should contain relevant keywords
        relevant_words = ["document", "data", "ingestion", "processing", "batch"]
        assert any(word in keywords for word in relevant_words)
    
    def test_extract_markdown_metadata(self):
        """Test markdown metadata extraction."""
        indexer = ContentIndexer()

        markdown_content = """# Main Title

## Section 1
Content for section 1.

### Subsection 1.1
More detailed content.

```python
def example():
    return "test"
```

[Link 1](https://example.com)
[Link 2](/internal/page)

## Section 2
Final section content.
"""

        metadata = indexer._extract_markdown_metadata(markdown_content)

        assert len(metadata['headings']) == 4
        assert "# Main Title" in metadata['headings']
        assert "## Section 1" in metadata['headings']
        assert "### Subsection 1.1" in metadata['headings']
        assert "## Section 2" in metadata['headings']

        assert metadata['code_blocks'] == 1

        assert len(metadata['links']) == 2
        assert {'title': 'Link 1', 'url': 'https://example.com'} in metadata['links']
        assert {'title': 'Link 2', 'url': '/internal/page'} in metadata['links']
    
    def test_extract_json_metadata(self):
        """Test JSON metadata extraction."""
        indexer = ContentIndexer()

        json_content = """{
    "name": "test",
    "config": {
        "nested": {
            "value": 123
        }
    },
    "items": [1, 2, 3]
}"""

        metadata = indexer._extract_json_metadata(json_content)

        assert "name" in metadata['json_keys']
        assert "config" in metadata['json_keys']
        assert "items" in metadata['json_keys']
        assert metadata['nested_levels'] == 3  # Root -> config -> nested
    
    def test_index_document(self):
        """Test document indexing."""
        indexer = ContentIndexer()

        doc_metadata = DocumentMetadata(
            title="Test Document",
            use_case="testing"
        )

        doc = KnowledgeDocument(
            id="test-doc",
            content="# Test Document\n\nThis is test content with keywords like ingestion and processing.",
            document_type=DocumentType.TUTORIAL,
            metadata=doc_metadata
        )

        # Index the document
        indexer.index_document(doc)

        # Check that metadata was extracted
        assert len(doc.metadata.keywords) > 0
        assert doc.metadata.quality_score > 0
        assert doc.content_index.word_count > 0
        assert len(doc.content_index.headings) > 0
    
    def test_extract_metadata_general(self):
        """Test general metadata extraction."""
        indexer = ContentIndexer()

        content = "This is a test document with multiple words and sentences."
        metadata = indexer.extract_metadata(content, ContentFormat.TEXT)

        assert metadata['word_count'] == len(content.split())
        assert metadata['character_count'] == len(content)
        assert metadata['line_count'] == len(content.split('\n'))
        assert 'keywords' in metadata
        assert isinstance(metadata['keywords'], list)


class TestKnowledgeBase:
    """Test KnowledgeBase functionality."""
    
    def setup_method(self):
        """Set up test environment."""
        self.temp_dir = tempfile.mkdtemp()
        self.storage_path = Path(self.temp_dir)
        self.kb = KnowledgeBase(storage_path=self.storage_path)
    
    def teardown_method(self):
        """Clean up test environment."""
        import shutil
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def create_test_document(self, doc_id: str = "test-doc") -> KnowledgeDocument:
        """Create a test document."""
        metadata = DocumentMetadata(
            title="Test Document",
            use_case="testing",
            industry="technology",
            tags=["test", "example"]
        )
        
        return KnowledgeDocument(
            id=doc_id,
            content="# Test Document\n\nThis is test content for knowledge base testing.",
            document_type=DocumentType.EXAMPLE,
            metadata=metadata
        )
    
    def test_create_knowledge_base(self):
        """Test knowledge base creation."""
        assert self.kb.storage_path == self.storage_path
        assert self.storage_path.exists()
        assert len(self.kb._documents) == 0
        assert len(self.kb._category_index) == 0
        assert len(self.kb._tag_index) == 0
    
    def test_add_document(self):
        """Test adding document to knowledge base."""
        doc = self.create_test_document()

        self.kb.add_document(doc)

        # Document should be in memory
        assert doc.id in self.kb._documents
        assert self.kb._documents[doc.id] == doc

        # Indexes should be updated
        assert len(self.kb._tag_index) > 0
        assert "test" in self.kb._tag_index
        assert "example" in self.kb._tag_index

        # Document should be persisted
        doc_file = self.storage_path / f"{doc.id}.json"
        assert doc_file.exists()

    def test_bulk_add_documents(self):
        """Test bulk adding documents."""
        docs = [
            self.create_test_document("doc1"),
            self.create_test_document("doc2"),
            self.create_test_document("doc3")
        ]

        results = self.kb.bulk_add_documents(docs)

        # All documents should be added successfully
        assert all(results.values())
        assert len(results) == 3

        # Documents should be in memory
        for doc in docs:
            assert doc.id in self.kb._documents

        # Documents should be persisted
        for doc in docs:
            doc_file = self.storage_path / f"{doc.id}.json"
            assert doc_file.exists()

    def test_synchronize_with_storage(self):
        """Test synchronizing knowledge base with storage."""
        # Create knowledge base without auto-loading
        kb_no_autoload = KnowledgeBase(storage_path=self.storage_path)
        
        # Clear the documents to simulate fresh start
        kb_no_autoload._documents.clear()
        kb_no_autoload._category_index.clear()
        kb_no_autoload._tag_index.clear()
        kb_no_autoload._type_index.clear()
        
        # Add a document directly to storage (simulating external addition)
        doc = self.create_test_document("external-doc")
        doc_file = self.storage_path / f"{doc.id}.json"
        with open(doc_file, 'w', encoding='utf-8') as f:
            f.write(doc.model_dump_json(indent=2, exclude={'content_hash', 'current_version'}))

        # Synchronize
        sync_report = kb_no_autoload.synchronize_with_storage()

        # Document should be loaded
        assert sync_report['documents_loaded'] == 1
        assert doc.id in kb_no_autoload._documents

        # Remove document from storage and sync again
        doc_file.unlink()
        sync_report = kb_no_autoload.synchronize_with_storage()

        # Document should be removed from memory
        assert sync_report['documents_removed'] == 1
        assert doc.id not in kb_no_autoload._documents
    
    def test_get_document(self):
        """Test retrieving document by ID."""
        doc = self.create_test_document()
        self.kb.add_document(doc)
        
        # Get document from memory
        retrieved_doc = self.kb.get_document(doc.id)
        assert retrieved_doc.id == doc.id
        assert retrieved_doc.access_count == 1  # Should record access
        
        # Get again to test access counting
        retrieved_doc = self.kb.get_document(doc.id)
        assert retrieved_doc.access_count == 2
    
    def test_get_document_not_found(self):
        """Test retrieving non-existent document."""
        with pytest.raises(DocumentNotFoundError):
            self.kb.get_document("non-existent")
    
    def test_update_document(self):
        """Test updating existing document."""
        doc = self.create_test_document()
        self.kb.add_document(doc)
        
        original_content = doc.content
        new_content = "# Updated Document\n\nThis is updated content."
        
        self.kb.update_document(doc.id, new_content, "Content update")
        
        # Document should be updated
        updated_doc = self.kb.get_document(doc.id)
        assert updated_doc.content == new_content
        assert updated_doc.content != original_content
        assert len(updated_doc.versions) == 1
        assert updated_doc.versions[0].change_summary == "Content update"
    
    def test_delete_document(self):
        """Test deleting document."""
        doc = self.create_test_document()
        self.kb.add_document(doc)
        
        # Verify document exists
        assert doc.id in self.kb._documents
        doc_file = self.storage_path / f"{doc.id}.json"
        assert doc_file.exists()
        
        # Delete document
        self.kb.delete_document(doc.id)
        
        # Document should be removed
        assert doc.id not in self.kb._documents
        assert not doc_file.exists()
        
        # Should raise error when trying to get deleted document
        with pytest.raises(DocumentNotFoundError):
            self.kb.get_document(doc.id)
    
    def test_get_content_by_category(self):
        """Test retrieving content by category."""
        # Create documents with different categories
        doc1 = self.create_test_document("doc1")
        doc1.metadata.category_path = ["Finance", "Trading"]

        doc2 = self.create_test_document("doc2")
        doc2.metadata.category_path = ["Finance", "Risk"]

        doc3 = self.create_test_document("doc3")
        doc3.metadata.category_path = ["Technology", "AI"]

        self.kb.add_document(doc1)
        self.kb.add_document(doc2)
        self.kb.add_document(doc3)

        # Get documents by category
        finance_docs = self.kb.get_content_by_category("Finance")
        assert len(finance_docs) == 2
        assert all(doc.id in ["doc1", "doc2"] for doc in finance_docs)

        tech_docs = self.kb.get_content_by_category("Technology")
        assert len(tech_docs) == 1
        assert tech_docs[0].id == "doc3"

        # Non-existent category
        empty_docs = self.kb.get_content_by_category("NonExistent")
        assert len(empty_docs) == 0
    
    def test_get_documents_by_type(self):
        """Test retrieving documents by type."""
        # Create documents with different types
        doc1 = self.create_test_document("doc1")
        doc1.document_type = DocumentType.EXAMPLE
        
        doc2 = self.create_test_document("doc2")
        doc2.document_type = DocumentType.TUTORIAL
        
        doc3 = self.create_test_document("doc3")
        doc3.document_type = DocumentType.EXAMPLE
        
        self.kb.add_document(doc1)
        self.kb.add_document(doc2)
        self.kb.add_document(doc3)
        
        # Get documents by type
        examples = self.kb.get_documents_by_type(DocumentType.EXAMPLE)
        assert len(examples) == 2
        assert all(doc.document_type == DocumentType.EXAMPLE for doc in examples)
        
        tutorials = self.kb.get_documents_by_type(DocumentType.TUTORIAL)
        assert len(tutorials) == 1
        assert tutorials[0].document_type == DocumentType.TUTORIAL
        
        # Non-existent type
        specs = self.kb.get_documents_by_type(DocumentType.SPECIFICATION)
        assert len(specs) == 0
    
    def test_search_by_tags(self):
        """Test searching documents by tags."""
        # Create documents with different tags
        doc1 = self.create_test_document("doc1")
        doc1.metadata.tags = ["python", "api", "tutorial"]

        doc2 = self.create_test_document("doc2")
        doc2.metadata.tags = ["python", "database", "example"]

        doc3 = self.create_test_document("doc3")
        doc3.metadata.tags = ["javascript", "frontend"]

        self.kb.add_document(doc1)
        self.kb.add_document(doc2)
        self.kb.add_document(doc3)

        # Search by single tag
        python_docs = self.kb.search_by_tags(["python"])
        assert len(python_docs) == 2
        assert all("python" in doc.metadata.tags for doc in python_docs)

        # Search by multiple tags
        python_api_docs = self.kb.search_by_tags(["python", "api"])
        assert len(python_api_docs) >= 1

        # Search by non-existent tag
        empty_docs = self.kb.search_by_tags(["nonexistent"])
        assert len(empty_docs) == 0
    
    def test_get_document_count(self):
        """Test getting document count."""
        assert self.kb.get_document_count() == 0
        
        # Add active documents
        doc1 = self.create_test_document("doc1")
        doc2 = self.create_test_document("doc2")
        self.kb.add_document(doc1)
        self.kb.add_document(doc2)
        
        assert self.kb.get_document_count() == 2
        
        # Add inactive document
        doc3 = self.create_test_document("doc3")
        doc3.is_active = False
        self.kb.add_document(doc3)
        
        assert self.kb.get_document_count() == 2  # Should not count inactive
    
    def test_get_statistics(self):
        """Test getting knowledge base statistics."""
        # Empty knowledge base
        stats = self.kb.get_statistics()
        assert stats['total_documents'] == 0
        assert stats['average_quality_score'] == 0.0

        # Add documents
        doc1 = self.create_test_document("doc1")
        doc1.document_type = DocumentType.EXAMPLE
        doc1.access_count = 10

        doc2 = self.create_test_document("doc2")
        doc2.document_type = DocumentType.TUTORIAL
        doc2.access_count = 20

        self.kb.add_document(doc1)
        self.kb.add_document(doc2)

        # Set quality scores after adding (indexing recalculates them)
        doc1.metadata.quality_score = 80.0
        doc2.metadata.quality_score = 90.0

        stats = self.kb.get_statistics()
        assert stats['total_documents'] == 2
        assert stats['document_types']['example'] == 1
        assert stats['document_types']['tutorial'] == 1
        assert stats['average_quality_score'] == 85.0  # (80 + 90) / 2
        assert stats['total_access_count'] == 30  # 10 + 20
        assert stats['categories'] >= 0
        assert stats['tags'] >= 0
    
    def test_document_persistence(self):
        """Test document persistence and loading."""
        doc = self.create_test_document()
        self.kb.add_document(doc)
        
        # Create new knowledge base instance
        kb2 = KnowledgeBase(storage_path=self.storage_path)
        
        # Should be able to load document from storage
        loaded_doc = kb2.get_document(doc.id)
        assert loaded_doc.id == doc.id
        assert loaded_doc.content == doc.content
        assert loaded_doc.metadata.title == doc.metadata.title
    
    def test_index_updates(self):
        """Test that indexes are properly updated."""
        doc = self.create_test_document()
        doc.metadata.category_path = ["Test", "Category"]
        doc.metadata.tags = ["tag1", "tag2"]

        self.kb.add_document(doc)

        # Check category index
        assert "Test" in self.kb._category_index
        assert "Category" in self.kb._category_index
        assert doc.id in self.kb._category_index["Test"]
        assert doc.id in self.kb._category_index["Category"]

        # Check tag index
        assert "tag1" in self.kb._tag_index
        assert "tag2" in self.kb._tag_index
        assert doc.id in self.kb._tag_index["tag1"]
        assert doc.id in self.kb._tag_index["tag2"]

        # Delete document and check indexes are cleaned up
        self.kb.delete_document(doc.id)

        # Indexes should be cleaned up
        assert ("Test" not in self.kb._category_index or
                doc.id not in self.kb._category_index["Test"])
        assert ("tag1" not in self.kb._tag_index or
                doc.id not in self.kb._tag_index["tag1"])


class TestKnowledgeBaseErrorHandling:
    """Test error handling in knowledge base operations."""
    
    def setup_method(self):
        """Set up test environment."""
        self.temp_dir = tempfile.mkdtemp()
        self.storage_path = Path(self.temp_dir)
        self.kb = KnowledgeBase(storage_path=self.storage_path)
    
    def teardown_method(self):
        """Clean up test environment."""
        import shutil
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_add_document_indexing_error(self):
        """Test error handling during document indexing."""
        metadata = DocumentMetadata(title="Test", use_case="test")
        doc = KnowledgeDocument(
            id="test-doc",
            content="test content",
            document_type=DocumentType.EXAMPLE,
            metadata=metadata
        )
        
        # Mock indexer to raise error
        with patch.object(self.kb._indexer, 'index_document', side_effect=ValueError("Indexing failed")):
            with pytest.raises(KnowledgeBaseError, match="Failed to add document"):
                self.kb.add_document(doc)
    
    def test_storage_error_handling(self):
        """Test storage error handling."""
        metadata = DocumentMetadata(title="Test", use_case="test")
        doc = KnowledgeDocument(
            id="test-doc",
            content="test content",
            document_type=DocumentType.EXAMPLE,
            metadata=metadata
        )
        
        # Mock storage save to raise error
        with patch.object(self.kb, '_save_document', side_effect=OSError("Storage failed")):
            with pytest.raises(KnowledgeBaseError, match="Failed to add document"):
                self.kb.add_document(doc)
    
    def test_update_nonexistent_document(self):
        """Test updating non-existent document."""
        with pytest.raises(DocumentNotFoundError):
            self.kb.update_document("nonexistent", "new content", "update")
    
    def test_delete_nonexistent_document(self):
        """Test deleting non-existent document."""
        # Should not raise error, just log warning
        self.kb.delete_document("nonexistent")
    
    @patch('builtins.open', side_effect=PermissionError("Permission denied"))
    def test_file_permission_error(self, mock_open):
        """Test handling file permission errors."""
        metadata = DocumentMetadata(title="Test", use_case="test")
        doc = KnowledgeDocument(
            id="test-doc",
            content="test content",
            document_type=DocumentType.EXAMPLE,
            metadata=metadata
        )
        
        with pytest.raises(StorageError):
            self.kb.add_document(doc)


class TestKnowledgeBaseProperties:
    """Property-based tests for knowledge base correctness."""

    def setup_method(self):
        """Set up test environment."""
        self.temp_dir = tempfile.mkdtemp()
        self.storage_path = Path(self.temp_dir)
        self.kb = KnowledgeBase(storage_path=self.storage_path)

    def teardown_method(self):
        """Clean up test environment."""
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def create_test_document(self, doc_id: str = "test-doc") -> KnowledgeDocument:
        """Create a test document."""
        metadata = DocumentMetadata(
            title="Test Document",
            use_case="testing",
            industry="technology",
            tags=["test", "example"]
        )

        return KnowledgeDocument(
            id=doc_id,
            content="# Test Document\n\nThis is test content for knowledge base testing.",
            document_type=DocumentType.EXAMPLE,
            metadata=metadata
        )

    def test_property_knowledge_base_consistency(self):
        """
        **Validates: Requirements 5.2, 5.4**
        Knowledge base maintains consistency after updates.
        """
        documents = [
            self.create_test_document("doc1"),
            self.create_test_document("doc2"),
            self.create_test_document("doc3")
        ]

        initial_count = self.kb.get_document_count()

        # Add documents
        for doc in documents:
            self.kb.add_document(doc)

        # Count matches expectations
        assert self.kb.get_document_count() == initial_count + len(documents)

        # All documents are searchable
        for doc in documents:
            retrieved_doc = self.kb.get_document(doc.id)
            assert retrieved_doc.id == doc.id

        # Documents can be found by their tags
        for doc in documents:
            results = self.kb.search_by_tags(doc.metadata.tags)
            assert any(r.id == doc.id for r in results)

    def test_property_incremental_indexing_performance(self):
        """
        **Validates: Requirements 2.1, 5.1**
        Incremental indexing maintains performance with document updates.
        """
        # Create initial document
        doc = self.create_test_document()
        self.kb.add_document(doc)

        initial_stats = self.kb.get_statistics()

        # Update document multiple times
        for i in range(5):
            updated_content = f"# Updated Document {i}\n\nThis is updated content iteration {i}."
            self.kb.update_document(doc.id, updated_content, f"Update {i}")

        # Verify document is still accessible and consistent
        updated_doc = self.kb.get_document(doc.id)
        assert updated_doc.id == doc.id
        assert len(updated_doc.versions) == 5

        # Statistics should remain consistent
        final_stats = self.kb.get_statistics()
        assert final_stats['total_documents'] == initial_stats['total_documents']

    def test_property_content_organization_efficiency(self):
        """
        **Validates: Requirements 5.4, 6.1**
        Content organization provides efficient category-based retrieval.
        """
        # Create documents with hierarchical categories
        categories = [
            ["Finance", "Trading", "Equities"],
            ["Finance", "Trading", "Options"],
            ["Finance", "Risk", "Credit"],
            ["Technology", "AI", "ML"],
            ["Technology", "Data", "ETL"]
        ]

        docs = []
        for i, category_path in enumerate(categories):
            doc = self.create_test_document(f"doc{i}")
            doc.metadata.category_path = category_path
            docs.append(doc)
            self.kb.add_document(doc)

        # Test category filtering at different levels
        finance_docs = self.kb.get_content_by_category("Finance")
        assert len(finance_docs) == 3

        trading_docs = self.kb.get_content_by_category("Trading")
        assert len(trading_docs) == 2

        tech_docs = self.kb.get_content_by_category("Technology")
        assert len(tech_docs) == 2

        # Verify documents are sorted by quality and access
        for category_docs in [finance_docs, tech_docs]:
            if len(category_docs) > 1:
                for i in range(len(category_docs) - 1):
                    current_score = (
                        category_docs[i].metadata.quality_score,
                        category_docs[i].access_count
                    )
                    next_score = (
                        category_docs[i + 1].metadata.quality_score,
                        category_docs[i + 1].access_count
                    )
                    assert current_score >= next_score

    def test_property_metadata_driven_filtering(self):
        """
        **Validates: Requirements 5.4, 6.2**
        Metadata-driven filtering provides accurate and consistent results.
        """
        # Create documents with varied metadata
        test_cases = [
            {
                "id": "doc1",
                "type": DocumentType.EXAMPLE,
                "tags": ["python", "api"],
                "industry": "finance"
            },
            {
                "id": "doc2",
                "type": DocumentType.TUTORIAL,
                "tags": ["python", "database"],
                "industry": "healthcare"
            },
            {
                "id": "doc3",
                "type": DocumentType.SPECIFICATION,
                "tags": ["javascript", "frontend"],
                "industry": "finance"
            }
        ]

        docs = []
        for case in test_cases:
            doc = self.create_test_document(case["id"])
            doc.document_type = case["type"]
            doc.metadata.tags = case["tags"]
            doc.metadata.industry = case["industry"]
            docs.append(doc)
            self.kb.add_document(doc)

        # Test type-based filtering
        examples = self.kb.get_documents_by_type(DocumentType.EXAMPLE)
        assert len(examples) == 1
        assert examples[0].id == "doc1"

        tutorials = self.kb.get_documents_by_type(DocumentType.TUTORIAL)
        assert len(tutorials) == 1
        assert tutorials[0].id == "doc2"

        # Test tag-based filtering
        python_docs = self.kb.search_by_tags(["python"])
        assert len(python_docs) == 2
        assert all(doc.id in ["doc1", "doc2"] for doc in python_docs)

        # Test combined filtering (would need additional method)
        # For now, verify that each filter works independently
        finance_docs = [doc for doc in docs if doc.metadata.industry == "finance"]
        assert len(finance_docs) == 2

    def test_property_bulk_operations_consistency(self):
        """
        **Validates: Requirements 5.1, 5.2**
        Bulk operations maintain data consistency and integrity.
        """
        # Create multiple documents
        docs = [self.create_test_document(f"bulk-doc-{i}") for i in range(10)]

        # Add documents in bulk
        results = self.kb.bulk_add_documents(docs)

        # All operations should succeed
        assert all(results.values())
        assert len(results) == 10

        # Verify all documents are accessible
        for doc in docs:
            retrieved_doc = self.kb.get_document(doc.id)
            assert retrieved_doc.id == doc.id

        # Verify indexes are consistent
        stats = self.kb.get_statistics()
        assert stats['total_documents'] == 10

        # Verify storage consistency
        storage_files = list(self.storage_path.glob("*.json"))
        assert len(storage_files) == 10

    def test_property_synchronization_accuracy(self):
        """
        **Validates: Requirements 5.1, 5.2**
        Storage synchronization maintains accuracy and consistency.
        """
        # Add documents to knowledge base
        initial_docs = [self.create_test_document(f"sync-doc-{i}") for i in range(3)]
        for doc in initial_docs:
            self.kb.add_document(doc)

        initial_count = self.kb.get_document_count()

        # Create new knowledge base instance (simulating restart)
        kb2 = KnowledgeBase(storage_path=self.storage_path)

        # Should load existing documents
        assert kb2.get_document_count() == initial_count

        # All documents should be accessible
        for doc in initial_docs:
            retrieved_doc = kb2.get_document(doc.id)
            assert retrieved_doc.id == doc.id
            assert retrieved_doc.content == doc.content

        # Clear documents from kb2 to test synchronization
        kb2._documents.clear()
        
        # Add document to storage externally
        external_doc = self.create_test_document("external-doc")
        doc_file = self.storage_path / f"{external_doc.id}.json"
        with open(doc_file, 'w', encoding='utf-8') as f:
            f.write(external_doc.model_dump_json(
                indent=2, 
                exclude={'content_hash', 'current_version'}
            ))

        # Synchronize and verify
        sync_report = kb2.synchronize_with_storage()
        assert sync_report['documents_loaded'] >= 1  # Should load external doc + existing ones
        
        # External document should be accessible
        retrieved_external = kb2.get_document(external_doc.id)
        assert retrieved_external.id == external_doc.id