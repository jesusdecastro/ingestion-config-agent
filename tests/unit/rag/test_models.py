"""
Unit tests for RAG knowledge base document models.

Tests document classification, metadata management, content indexing,
and versioning capabilities.
"""

from datetime import datetime

import pytest

from src.odcs_agent.rag.models import (
    DocumentType,
    ContentFormat,
    DocumentMetadata,
    DocumentVersion,
    ContentIndex,
    KnowledgeDocument,
    DocumentSearchResult
)


class TestDocumentMetadata:
    """Test DocumentMetadata model functionality."""

    def test_create_basic_metadata(self):
        """Test creating basic document metadata."""
        metadata = DocumentMetadata(
            title="Test Document",
            author="test_user",
            industry="finance",
            use_case="data_ingestion"
        )

        assert metadata.title == "Test Document"
        assert metadata.author == "test_user"
        assert metadata.industry == "finance"
        assert metadata.use_case == "data_ingestion"
        assert metadata.language == "en"  # Default value
        assert metadata.tags == []
        assert metadata.keywords == []
        assert metadata.quality_score == 0.0

    def test_title_validation(self):
        """Test title validation."""
        # Empty title should raise error
        with pytest.raises(ValueError, match="Document title cannot be empty"):
            DocumentMetadata(title="", use_case="test")

        # Whitespace-only title should raise error
        with pytest.raises(ValueError, match="Document title cannot be empty"):
            DocumentMetadata(title="   ", use_case="test")

        # Valid title should work
        metadata = DocumentMetadata(title="  Valid Title  ", use_case="test")
        assert metadata.title == "Valid Title"

    def test_tag_normalization(self):
        """Test tag list normalization."""
        metadata = DocumentMetadata(
            title="Test",
            use_case="test",
            tags=["  Finance  ", "DATA", "", "  ingestion  "]
        )

        assert metadata.tags == ["finance", "data", "ingestion"]

    def test_quality_score_validation(self):
        """Test quality score validation."""
        # Valid score
        metadata = DocumentMetadata(title="Test", use_case="test", quality_score=75.5)
        assert metadata.quality_score == 75.5

        # Invalid scores
        with pytest.raises(ValueError, match="Quality score must be between 0.0 and 100.0"):
            DocumentMetadata(title="Test", use_case="test", quality_score=-1.0)

        with pytest.raises(ValueError, match="Quality score must be between 0.0 and 100.0"):
            DocumentMetadata(title="Test", use_case="test", quality_score=101.0)

    def test_add_tag(self):
        """Test adding tags dynamically."""
        metadata = DocumentMetadata(title="Test", use_case="test")

        metadata.add_tag("Finance")
        metadata.add_tag("  DATA  ")
        metadata.add_tag("finance")  # Duplicate

        assert metadata.tags == ["finance", "data"]

    def test_add_keyword(self):
        """Test adding keywords dynamically."""
        metadata = DocumentMetadata(title="Test", use_case="test")

        metadata.add_keyword("ingestion")
        metadata.add_keyword("  BATCH  ")
        metadata.add_keyword("ingestion")  # Duplicate

        assert metadata.keywords == ["ingestion", "batch"]

    def test_set_category_path(self):
        """Test setting hierarchical category path."""
        metadata = DocumentMetadata(title="Test", use_case="test")

        metadata.set_category_path(["  Finance  ", "Trading", "", "  Options  "])
        assert metadata.category_path == ["Finance", "Trading", "Options"]


class TestDocumentVersion:
    """Test DocumentVersion model functionality."""

    def test_create_version(self):
        """Test creating document version."""
        version = DocumentVersion(
            version="1.0.0",
            change_summary="Initial version",
            content_hash="abc123",
            created_by="test_user"
        )

        assert version.version == "1.0.0"
        assert version.change_summary == "Initial version"
        assert version.content_hash == "abc123"
        assert version.created_by == "test_user"
        assert version.previous_version is None
        assert isinstance(version.created_at, datetime)

    def test_version_validation(self):
        """Test version field validation."""
        # Empty version should raise error
        with pytest.raises(ValueError, match="Field cannot be empty"):
            DocumentVersion(version="", change_summary="test", content_hash="abc")

        # Empty change summary should raise error
        with pytest.raises(ValueError, match="Field cannot be empty"):
            DocumentVersion(version="1.0.0", change_summary="", content_hash="abc")


class TestContentIndex:
    """Test ContentIndex model functionality."""

    def test_create_content_index(self):
        """Test creating content index."""
        index = ContentIndex()

        assert index.sections == {}
        assert not index.headings
        assert index.code_blocks == []
        assert index.links == []
        assert index.images == []
        assert index.word_count == 0
        assert index.reading_time_minutes == 0

    def test_calculate_reading_time(self):
        """Test reading time calculation."""
        index = ContentIndex(word_count=400)
        index.calculate_reading_time()

        assert index.reading_time_minutes == 2  # 400 words / 200 wpm

        # Minimum 1 minute
        index.word_count = 50
        index.calculate_reading_time()
        assert index.reading_time_minutes == 1

    def test_add_section(self):
        """Test adding document sections."""
        index = ContentIndex()

        index.add_section("Introduction", "This is the intro")
        index.add_section("  Conclusion  ", "  This is the end  ")
        index.add_section("", "Empty heading")  # Should be ignored
        index.add_section("Valid", "")  # Should be ignored

        assert len(index.sections) == 2
        assert index.sections["Introduction"] == "This is the intro"
        assert index.sections["Conclusion"] == "This is the end"

    def test_add_code_block(self):
        """Test adding code blocks."""
        index = ContentIndex()

        index.add_code_block("python", "print('hello')")
        index.add_code_block("", "console.log('test')")
        index.add_code_block("sql", "")  # Should be ignored

        assert len(index.code_blocks) == 2
        assert index.code_blocks[0] == {"language": "python", "code": "print('hello')"}
        assert index.code_blocks[1] == {"language": "text", "code": "console.log('test')"}

    def test_add_link(self):
        """Test adding links."""
        index = ContentIndex()

        index.add_link("https://example.com", "Example", "external")
        index.add_link("  /internal  ", "  Internal Page  ")
        index.add_link("", "Empty URL")  # Should be ignored

        assert len(index.links) == 2
        assert index.links[0] == {
            "url": "https://example.com",
            "title": "Example",
            "type": "external"
        }
        assert index.links[1] == {
            "url": "/internal",
            "title": "Internal Page",
            "type": "external"  # Default
        }


class TestKnowledgeDocument:
    """Test KnowledgeDocument model functionality."""
    
    def test_create_knowledge_document(self):
        """Test creating knowledge document."""
        metadata = DocumentMetadata(
            title="Test Document",
            use_case="testing"
        )
        
        doc = KnowledgeDocument(
            id="test-doc-1",
            content="# Test Document\n\nThis is test content.",
            document_type=DocumentType.TUTORIAL,
            metadata=metadata
        )
        
        assert doc.id == "test-doc-1"
        assert doc.content == "# Test Document\n\nThis is test content."
        assert doc.document_type == DocumentType.TUTORIAL
        assert doc.content_format == ContentFormat.MARKDOWN  # Default
        assert doc.metadata.title == "Test Document"
        assert doc.is_active is True
        assert doc.access_count == 0
        assert doc.embedding is None
        assert len(doc.versions) == 0
    
    def test_document_validation(self):
        """Test document field validation."""
        metadata = DocumentMetadata(title="Test", use_case="test")
        
        # Empty ID should raise error
        with pytest.raises(ValueError, match="Document ID cannot be empty"):
            KnowledgeDocument(
                id="",
                content="test",
                document_type=DocumentType.EXAMPLE,
                metadata=metadata
            )
        
        # Empty content should raise error
        with pytest.raises(ValueError, match="Document content cannot be empty"):
            KnowledgeDocument(
                id="test",
                content="",
                document_type=DocumentType.EXAMPLE,
                metadata=metadata
            )
    
    def test_embedding_validation(self):
        """Test embedding validation."""
        metadata = DocumentMetadata(title="Test", use_case="test")
        
        # Valid embedding
        doc = KnowledgeDocument(
            id="test",
            content="test content",
            document_type=DocumentType.EXAMPLE,
            metadata=metadata,
            embedding=[0.1, 0.2, 0.3]
        )
        assert doc.embedding == [0.1, 0.2, 0.3]
        
        # Empty embedding list should raise error
        with pytest.raises(ValueError, match="Embedding cannot be empty list"):
            KnowledgeDocument(
                id="test",
                content="test content",
                document_type=DocumentType.EXAMPLE,
                metadata=metadata,
                embedding=[]
            )
        
        # Non-numeric embedding should raise error (Pydantic validation)
        with pytest.raises(ValueError):  # Pydantic will raise ValidationError, but pytest converts it
            KnowledgeDocument(
                id="test",
                content="test content",
                document_type=DocumentType.EXAMPLE,
                metadata=metadata,
                embedding=[0.1, "invalid", 0.3]
            )
    
    def test_content_hash(self):
        """Test content hash computation."""
        metadata = DocumentMetadata(title="Test", use_case="test")
        
        doc = KnowledgeDocument(
            id="test",
            content="test content",
            document_type=DocumentType.EXAMPLE,
            metadata=metadata
        )
        
        # Hash should be consistent
        hash1 = doc.content_hash
        hash2 = doc.content_hash
        assert hash1 == hash2
        
        # Different content should have different hash
        doc2 = KnowledgeDocument(
            id="test2",
            content="different content",
            document_type=DocumentType.EXAMPLE,
            metadata=metadata
        )
        
        assert doc.content_hash != doc2.content_hash
    
    def test_current_version(self):
        """Test current version property."""
        metadata = DocumentMetadata(title="Test", use_case="test")
        
        doc = KnowledgeDocument(
            id="test",
            content="test content",
            document_type=DocumentType.EXAMPLE,
            metadata=metadata
        )
        
        # No versions should return default
        assert doc.current_version == "1.0.0"
        
        # Add version
        doc.create_version("Initial version")
        assert doc.current_version == "1.0.0"
        
        # Add another version
        doc.create_version("Second version")
        assert doc.current_version == "1.0.1"
    
    def test_create_version(self):
        """Test version creation."""
        metadata = DocumentMetadata(title="Test", use_case="test")
        
        doc = KnowledgeDocument(
            id="test",
            content="test content",
            document_type=DocumentType.EXAMPLE,
            metadata=metadata
        )
        
        # Create first version
        version1 = doc.create_version("Initial version", "user1")
        assert version1.version == "1.0.0"
        assert version1.change_summary == "Initial version"
        assert version1.created_by == "user1"
        assert version1.previous_version is None
        assert len(doc.versions) == 1
        
        # Create second version
        version2 = doc.create_version("Updated content", "user2")
        assert version2.version == "1.0.1"
        assert version2.previous_version == "1.0.0"
        assert len(doc.versions) == 2
    
    def test_record_access(self):
        """Test access recording."""
        metadata = DocumentMetadata(title="Test", use_case="test")
        
        doc = KnowledgeDocument(
            id="test",
            content="test content",
            document_type=DocumentType.EXAMPLE,
            metadata=metadata
        )
        
        assert doc.access_count == 0
        assert doc.last_accessed is None
        
        doc.record_access()
        assert doc.access_count == 1
        assert doc.last_accessed is not None
        
        doc.record_access()
        assert doc.access_count == 2
    
    def test_update_content(self):
        """Test content updating with versioning."""
        metadata = DocumentMetadata(title="Test", use_case="test")
        
        doc = KnowledgeDocument(
            id="test",
            content="original content",
            document_type=DocumentType.EXAMPLE,
            metadata=metadata
        )
        
        original_content = doc.content
        
        # Update content
        doc.update_content("updated content", "Content update", "user1")
        
        assert doc.content == "updated content"
        assert doc.content != original_content
        assert len(doc.versions) == 1
        assert doc.versions[0].change_summary == "Content update"
        assert doc.versions[0].created_by == "user1"
        assert doc.updated_at is not None
    
    def test_set_embedding(self):
        """Test setting embedding."""
        metadata = DocumentMetadata(title="Test", use_case="test")
        
        doc = KnowledgeDocument(
            id="test",
            content="test content",
            document_type=DocumentType.EXAMPLE,
            metadata=metadata
        )
        
        # Set valid embedding
        embedding = [0.1, 0.2, 0.3, 0.4]
        doc.set_embedding(embedding)
        assert doc.embedding == embedding
        
        # Empty embedding should raise error
        with pytest.raises(ValueError, match="Embedding cannot be empty"):
            doc.set_embedding([])
        
        # Invalid embedding should raise error
        with pytest.raises(ValueError, match="Embedding must contain only numeric values"):
            doc.set_embedding([0.1, "invalid"])
    
    def test_calculate_quality_score(self):
        """Test quality score calculation."""
        metadata = DocumentMetadata(
            title="Test Document",
            use_case="testing",
            industry="finance",
            tags=["test", "quality"],
            keywords=["document", "test"]
        )

        # Create document with substantial content
        content = "# Test Document\n\n" + "This is test content. " * 100  # ~400 words

        doc = KnowledgeDocument(
            id="test",
            content=content,
            document_type=DocumentType.EXAMPLE,
            metadata=metadata,
            access_count=50
        )

        # Update content index to reflect content
        doc.content_index.word_count = 400
        doc.content_index.headings = ["# Test Document"]

        score = doc.calculate_quality_score()

        # Score should be > 0 based on content length, structure, metadata, and usage
        assert score > 0
        assert score <= 100
        assert doc.metadata.quality_score == score

    def test_add_related_document(self):
        """Test adding related document references."""
        metadata = DocumentMetadata(title="Test", use_case="test")

        doc = KnowledgeDocument(
            id="test",
            content="test content",
            document_type=DocumentType.EXAMPLE,
            metadata=metadata
        )

        doc.add_related_document("related-doc-1")
        doc.add_related_document("related-doc-2")
        doc.add_related_document("related-doc-1")  # Duplicate

        assert len(doc.metadata.related_documents) == 2
        assert "related-doc-1" in doc.metadata.related_documents
        assert "related-doc-2" in doc.metadata.related_documents


class TestDocumentSearchResult:
    """Test DocumentSearchResult model functionality."""

    def test_create_search_result(self):
        """Test creating search result."""
        metadata = DocumentMetadata(title="Test", use_case="test")
        doc = KnowledgeDocument(
            id="test",
            content="test content",
            document_type=DocumentType.EXAMPLE,
            metadata=metadata
        )

        result = DocumentSearchResult(
            document=doc,
            relevance_score=0.85,
            confidence_level="high",
            matched_sections=["introduction", "conclusion"]
        )

        assert result.document.id == "test"
        assert result.relevance_score == 0.85
        assert result.confidence_level == "high"
        assert result.matched_sections == ["introduction", "conclusion"]
        assert result.highlighted_content is None

    def test_relevance_score_validation(self):
        """Test relevance score validation."""
        metadata = DocumentMetadata(title="Test", use_case="test")
        doc = KnowledgeDocument(
            id="test",
            content="test content",
            document_type=DocumentType.EXAMPLE,
            metadata=metadata
        )

        # Valid score
        result = DocumentSearchResult(
            document=doc,
            relevance_score=0.5,
            confidence_level="medium"
        )
        assert result.relevance_score == 0.5

        # Invalid scores
        with pytest.raises(ValueError, match="Relevance score must be between 0.0 and 1.0"):
            DocumentSearchResult(
                document=doc,
                relevance_score=-0.1,
                confidence_level="low"
            )

        with pytest.raises(ValueError, match="Relevance score must be between 0.0 and 1.0"):
            DocumentSearchResult(
                document=doc,
                relevance_score=1.1,
                confidence_level="high"
            )

    def test_confidence_level_validation(self):
        """Test confidence level validation."""
        metadata = DocumentMetadata(title="Test", use_case="test")
        doc = KnowledgeDocument(
            id="test",
            content="test content",
            document_type=DocumentType.EXAMPLE,
            metadata=metadata
        )

        # Valid levels
        for level in ["high", "medium", "low"]:
            result = DocumentSearchResult(
                document=doc,
                relevance_score=0.5,
                confidence_level=level
            )
            assert result.confidence_level == level

        # Invalid level
        with pytest.raises(ValueError, match="Confidence level must be one of"):
            DocumentSearchResult(
                document=doc,
                relevance_score=0.5,
                confidence_level="invalid"
            )


# Integration tests for document content processing
class TestDocumentContentProcessing:
    """Test document content processing and indexing."""

    def test_markdown_content_extraction(self):
        """Test markdown content metadata extraction."""
        markdown_content = """# Main Title

## Introduction
This is the introduction section.

### Subsection
More content here.

```python
def hello():
    print("Hello, World!")
```

[External Link](https://example.com)
[Internal Link](/docs/guide)
"""

        metadata = DocumentMetadata(title="Temp Title", use_case="test")  # Valid title initially

        doc = KnowledgeDocument(
            id="test-md",
            content=markdown_content,
            document_type=DocumentType.TUTORIAL,
            content_format=ContentFormat.MARKDOWN,
            metadata=metadata
        )

        # Temporarily bypass validation to test extraction
        doc.metadata.__dict__['title'] = ""

        # Extract metadata from content
        doc.extract_metadata_from_content()

        # Title should be extracted from first heading
        assert doc.metadata.title == "Main Title"

        # Headings should be indexed
        assert len(doc.content_index.headings) == 3
        assert "# Main Title" in doc.content_index.headings
        assert "## Introduction" in doc.content_index.headings
        assert "### Subsection" in doc.content_index.headings

        # Word count should be calculated
        assert doc.content_index.word_count > 0
        assert doc.content_index.reading_time_minutes >= 1

    def test_json_content_processing(self):
        """Test JSON content processing."""
        json_content = """{
    "name": "Test DataContract",
    "version": "1.0.0",
    "metadata": {
        "description": "Test contract",
        "tags": ["test", "example"]
    },
    "ingestion": {
        "type": "batch",
        "schedule": "daily"
    }
}"""

        metadata = DocumentMetadata(title="JSON Example", use_case="test")

        doc = KnowledgeDocument(
            id="test-json",
            content=json_content,
            document_type=DocumentType.EXAMPLE,
            content_format=ContentFormat.JSON,
            metadata=metadata
        )

        # Update content index
        doc._update_content_index()

        # JSON keys should be indexed as sections
        assert len(doc.content_index.sections) > 0
        assert "name" in doc.content_index.sections
        assert doc.content_index.sections["name"] == "Test DataContract"