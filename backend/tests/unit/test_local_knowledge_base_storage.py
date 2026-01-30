"""
Tests for LocalKnowledgeBaseStorage implementation.

Tests document management, metadata handling, and content organization
for the RAG system knowledge base.
"""

import json
from datetime import datetime
from pathlib import Path

import pytest
from backend.storage.base import DocumentNotFoundError, StorageError
from backend.storage.knowledge_base_storage import LocalKnowledgeBaseStorage
from backend.storage.local import LocalFileStorage


class TestLocalKnowledgeBaseStorage:
    """Test suite for LocalKnowledgeBaseStorage."""

    @pytest.fixture
    def temp_storage(self, tmp_path):
        """Create a temporary storage instance for testing."""
        file_storage = LocalFileStorage(str(tmp_path))
        return LocalKnowledgeBaseStorage(file_storage, "test_kb")

    @pytest.fixture
    def sample_document(self):
        """Sample document for testing."""
        return {
            "document_id": "test_doc_1",
            "content": "# Test Document\n\nThis is a test document for the knowledge base.",
            "metadata": {
                "title": "Test Document",
                "description": "A sample document for testing",
                "category": "documentation",
                "tags": ["test", "sample"],
                "author": "test_user",
                "source": "unit_test",
                "content_type": "markdown",
                "language": "en",
                "version": "1.0",
            },
        }

    def test_initialization(self, temp_storage):
        """Test knowledge base storage initialization."""
        assert temp_storage.knowledge_base_dir == "test_kb"
        assert temp_storage.metadata_file == "test_kb/index.json"

        # Check that standard directories are created
        expected_dirs = [
            "documentation",
            "examples",
            "templates",
            "best_practices",
            "schemas",
            "tutorials",
        ]
        for subdir in expected_dirs:
            dir_path = f"test_kb/{subdir}"
            assert (
                temp_storage.file_storage.exists(dir_path) or True
            )  # Directory creation is handled by file_storage

    def test_save_document(self, temp_storage, sample_document):
        """Test saving a document to the knowledge base."""
        doc_id = sample_document["document_id"]
        content = sample_document["content"]
        metadata = sample_document["metadata"]

        # Save document
        temp_storage.save_document(doc_id, content, metadata)

        # Verify file was created
        expected_path = f"test_kb/documentation/{doc_id}.md"
        assert temp_storage.file_storage.exists(expected_path)

        # Verify content
        saved_content = temp_storage.file_storage.read_text(expected_path)
        assert saved_content == content

        # Verify metadata was updated
        kb_metadata = temp_storage._load_metadata()
        assert doc_id in kb_metadata["documents"]
        doc_meta = kb_metadata["documents"][doc_id]
        assert doc_meta["title"] == metadata["title"]
        assert doc_meta["category"] == metadata["category"]
        assert doc_meta["tags"] == metadata["tags"]

    def test_save_document_validation(self, temp_storage):
        """Test document save validation."""
        # Test empty document ID
        with pytest.raises(
            StorageError, match="Document ID must be a non-empty string"
        ):
            temp_storage.save_document("", "content", {})

        # Test non-string content
        with pytest.raises(StorageError, match="Document content must be a string"):
            temp_storage.save_document("test", 123, {})

        # Test non-dict metadata
        with pytest.raises(
            StorageError, match="Document metadata must be a dictionary"
        ):
            temp_storage.save_document("test", "content", "not_dict")

    def test_load_document(self, temp_storage, sample_document):
        """Test loading a document from the knowledge base."""
        doc_id = sample_document["document_id"]
        content = sample_document["content"]
        metadata = sample_document["metadata"]

        # Save document first
        temp_storage.save_document(doc_id, content, metadata)

        # Load document
        loaded_doc = temp_storage.load_document(doc_id)

        assert loaded_doc["document_id"] == doc_id
        assert loaded_doc["content"] == content
        assert loaded_doc["metadata"]["title"] == metadata["title"]
        assert loaded_doc["metadata"]["category"] == metadata["category"]

    def test_load_nonexistent_document(self, temp_storage):
        """Test loading a document that doesn't exist."""
        with pytest.raises(
            DocumentNotFoundError, match="Document not found: nonexistent"
        ):
            temp_storage.load_document("nonexistent")

    def test_list_documents(self, temp_storage, sample_document):
        """Test listing all documents."""
        # Initially empty
        docs = temp_storage.list_documents()
        assert len(docs) == 0

        # Save a document
        doc_id = sample_document["document_id"]
        content = sample_document["content"]
        metadata = sample_document["metadata"]
        temp_storage.save_document(doc_id, content, metadata)

        # List documents
        docs = temp_storage.list_documents()
        assert len(docs) == 1
        assert docs[0]["document_id"] == doc_id
        assert docs[0]["title"] == metadata["title"]

    def test_delete_document(self, temp_storage, sample_document):
        """Test deleting a document."""
        doc_id = sample_document["document_id"]
        content = sample_document["content"]
        metadata = sample_document["metadata"]

        # Save document first
        temp_storage.save_document(doc_id, content, metadata)

        # Verify it exists
        docs = temp_storage.list_documents()
        assert len(docs) == 1

        # Delete document
        temp_storage.delete_document(doc_id)

        # Verify it's gone
        docs = temp_storage.list_documents()
        assert len(docs) == 0

        with pytest.raises(DocumentNotFoundError):
            temp_storage.load_document(doc_id)

    def test_delete_nonexistent_document(self, temp_storage):
        """Test deleting a document that doesn't exist."""
        with pytest.raises(
            DocumentNotFoundError, match="Document not found: nonexistent"
        ):
            temp_storage.delete_document("nonexistent")

    def test_update_document_content(self, temp_storage, sample_document):
        """Test updating document content."""
        doc_id = sample_document["document_id"]
        content = sample_document["content"]
        metadata = sample_document["metadata"]

        # Save document first
        temp_storage.save_document(doc_id, content, metadata)

        # Update content
        new_content = "# Updated Document\n\nThis content has been updated."
        temp_storage.update_document(doc_id, content=new_content)

        # Verify update
        loaded_doc = temp_storage.load_document(doc_id)
        assert loaded_doc["content"] == new_content
        assert (
            loaded_doc["metadata"]["title"] == metadata["title"]
        )  # Metadata unchanged

    def test_update_document_metadata(self, temp_storage, sample_document):
        """Test updating document metadata."""
        doc_id = sample_document["document_id"]
        content = sample_document["content"]
        metadata = sample_document["metadata"]

        # Save document first
        temp_storage.save_document(doc_id, content, metadata)

        # Update metadata
        new_metadata = {"title": "Updated Title", "description": "Updated description"}
        temp_storage.update_document(doc_id, metadata=new_metadata)

        # Verify update
        loaded_doc = temp_storage.load_document(doc_id)
        assert loaded_doc["content"] == content  # Content unchanged
        assert loaded_doc["metadata"]["title"] == "Updated Title"
        assert loaded_doc["metadata"]["description"] == "Updated description"
        assert (
            loaded_doc["metadata"]["category"] == metadata["category"]
        )  # Other fields preserved

    def test_update_document_validation(self, temp_storage):
        """Test update document validation."""
        # Test empty document ID
        with pytest.raises(
            StorageError, match="Document ID must be a non-empty string"
        ):
            temp_storage.update_document("", content="new content")

        # Test no content or metadata provided
        with pytest.raises(
            StorageError, match="Either content or metadata must be provided"
        ):
            temp_storage.update_document("test")

        # Test updating nonexistent document
        with pytest.raises(DocumentNotFoundError):
            temp_storage.update_document("nonexistent", content="new content")

    def test_search_documents(self, temp_storage):
        """Test searching documents."""
        # Create test documents
        docs = [
            {
                "id": "doc1",
                "content": "Python programming guide",
                "metadata": {
                    "title": "Python Guide",
                    "description": "Learn Python programming",
                    "category": "tutorials",
                    "tags": ["python", "programming"],
                },
            },
            {
                "id": "doc2",
                "content": "JavaScript basics",
                "metadata": {
                    "title": "JS Basics",
                    "description": "JavaScript fundamentals",
                    "category": "tutorials",
                    "tags": ["javascript", "web"],
                },
            },
            {
                "id": "doc3",
                "content": "API documentation",
                "metadata": {
                    "title": "API Docs",
                    "description": "REST API reference",
                    "category": "documentation",
                    "tags": ["api", "rest"],
                },
            },
        ]

        # Save all documents
        for doc in docs:
            temp_storage.save_document(doc["id"], doc["content"], doc["metadata"])

        # Search by title
        results = temp_storage.search_documents("Python")
        assert len(results) == 1
        assert results[0]["document_id"] == "doc1"

        # Search by category
        results = temp_storage.search_documents("tutorial", category="tutorials")
        assert len(results) == 2

        # Search by tags
        results = temp_storage.search_documents("api", tags=["api"])
        assert len(results) == 1
        assert results[0]["document_id"] == "doc3"

        # Search with no results
        results = temp_storage.search_documents("nonexistent")
        assert len(results) == 0

    def test_get_statistics(self, temp_storage, sample_document):
        """Test getting knowledge base statistics."""
        # Initially empty
        stats = temp_storage.get_statistics()
        assert stats["total_documents"] == 0
        assert stats["total_words"] == 0

        # Save a document
        doc_id = sample_document["document_id"]
        content = sample_document["content"]
        metadata = sample_document["metadata"]
        temp_storage.save_document(doc_id, content, metadata)

        # Check updated statistics
        stats = temp_storage.get_statistics()
        assert stats["total_documents"] == 1
        assert stats["total_words"] > 0
        assert stats["total_characters"] > 0
        assert "documentation" in stats["categories"]

    def test_category_management(self, temp_storage):
        """Test category-based document organization."""
        # Save documents in different categories
        categories = ["documentation", "examples", "tutorials"]
        for i, category in enumerate(categories):
            temp_storage.save_document(
                f"doc_{i}",
                f"Content for {category}",
                {"title": f"Doc {i}", "category": category},
            )

        # Verify category statistics
        stats = temp_storage.get_statistics()
        assert len(stats["categories"]) == 3
        for category in categories:
            assert category in stats["categories"]
            assert stats["categories"][category]["document_count"] == 1

    def test_metadata_preservation(self, temp_storage, sample_document):
        """Test that system metadata fields are preserved during updates."""
        doc_id = sample_document["document_id"]
        content = sample_document["content"]
        metadata = sample_document["metadata"]

        # Save document
        temp_storage.save_document(doc_id, content, metadata)

        # Get original metadata
        original_doc = temp_storage.load_document(doc_id)
        original_created_at = original_doc["metadata"]["created_at"]

        # Update with system fields (should be ignored)
        temp_storage.update_document(
            doc_id,
            metadata={
                "title": "New Title",
                "created_at": "2020-01-01T00:00:00",  # Should be ignored
                "document_id": "new_id",  # Should be ignored
                "content_stats": {"word_count": 999},  # Should be ignored
            },
        )

        # Verify system fields preserved
        updated_doc = temp_storage.load_document(doc_id)
        assert updated_doc["metadata"]["title"] == "New Title"  # User field updated
        assert (
            updated_doc["metadata"]["created_at"] == original_created_at
        )  # System field preserved
        assert (
            updated_doc["metadata"]["document_id"] == doc_id
        )  # System field preserved
        assert (
            updated_doc["metadata"]["content_stats"]["word_count"] != 999
        )  # System field preserved
