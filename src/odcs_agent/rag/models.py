"""
Knowledge base document models for RAG system.

Provides document classification, metadata management, and content indexing
for efficient retrieval in the Template Knowledge System.
"""

import hashlib
import json
import re
from datetime import datetime
from enum import Enum
from typing import Optional

from pydantic import Field, field_validator, computed_field, ConfigDict

from ..models.base import ODCSBaseModel


class DocumentType(str, Enum):
    """Document classification types for knowledge base organization."""
    
    SPECIFICATION = "specification"
    EXAMPLE = "example"
    BEST_PRACTICE = "best_practice"
    TUTORIAL = "tutorial"


class ContentFormat(str, Enum):
    """Supported content formats for knowledge documents."""
    
    MARKDOWN = "markdown"
    JSON = "json"
    YAML = "yaml"
    TEXT = "text"


class DocumentMetadata(ODCSBaseModel):
    """Metadata for knowledge base documents with automatic tagging."""

    title: str = Field(..., description="Document title")
    author: str = Field(default="system", description="Document author")
    source: Optional[str] = Field(None, description="Original source or URL")
    language: str = Field(default="en", description="Content language")
    industry: Optional[str] = Field(None, description="Industry classification")
    use_case: Optional[str] = Field(None, description="Primary use case")
    complexity_level: Optional[str] = Field(None, description="Content complexity")
    tags: list[str] = Field(default_factory=list, description="Content tags")
    keywords: list[str] = Field(default_factory=list, description="Extracted keywords")
    category_path: list[str] = Field(
        default_factory=list, description="Hierarchical category path"
    )
    related_documents: list[str] = Field(
        default_factory=list, description="Related document IDs"
    )
    quality_score: float = Field(
        default=0.0, description="Content quality score (0-100)"
    )
    
    @field_validator('title')
    @classmethod
    def validate_title(cls, v: str) -> str:
        """Validate title is not empty."""
        if not v or not v.strip():
            raise ValueError("Document title cannot be empty")
        return v.strip()

    @field_validator('tags', 'keywords')
    @classmethod
    def validate_tag_lists(cls, v: list[str]) -> list[str]:
        """Validate and normalize tag lists."""
        return [tag.strip().lower() for tag in v if tag.strip()]

    @field_validator('quality_score')
    @classmethod
    def validate_quality_score(cls, v: float) -> float:
        """Validate quality score is within valid range."""
        if not 0.0 <= v <= 100.0:
            raise ValueError("Quality score must be between 0.0 and 100.0")
        return v

    def add_tag(self, tag: str) -> None:
        """Add a tag if not already present."""
        normalized_tag = tag.strip().lower()
        if normalized_tag and normalized_tag not in self.tags:
            self.tags = self.tags + [normalized_tag]

    def add_keyword(self, keyword: str) -> None:
        """Add a keyword if not already present."""
        normalized_keyword = keyword.strip().lower()
        if normalized_keyword and normalized_keyword not in self.keywords:
            self.keywords = self.keywords + [normalized_keyword]

    def set_category_path(self, path: list[str]) -> None:
        """Set hierarchical category path."""
        self.category_path = [p.strip() for p in path if p.strip()]


class DocumentVersion(ODCSBaseModel):
    """Document version tracking for rollback capabilities."""

    version: str = Field(..., description="Version identifier")
    created_at: datetime = Field(
        default_factory=datetime.now, description="Version creation timestamp"
    )
    created_by: str = Field(default="system", description="Version creator")
    change_summary: str = Field(..., description="Summary of changes")
    content_hash: str = Field(..., description="Content hash for integrity")
    previous_version: Optional[str] = Field(None, description="Previous version ID")

    @field_validator('version', 'change_summary')
    @classmethod
    def validate_required_strings(cls, v: str) -> str:
        """Validate required string fields are not empty."""
        if not v or not v.strip():
            raise ValueError("Field cannot be empty")
        return v.strip()


class ContentIndex(ODCSBaseModel):
    """Content indexing structure for efficient retrieval."""

    sections: dict[str, str] = Field(
        default_factory=dict, description="Document sections with content"
    )
    headings: list[str] = Field(
        default_factory=list, description="Document headings hierarchy"
    )
    code_blocks: list[dict[str, str]] = Field(
        default_factory=list, description="Code blocks with language info"
    )
    links: list[dict[str, str]] = Field(
        default_factory=list, description="External and internal links"
    )
    images: list[dict[str, str]] = Field(
        default_factory=list, description="Image references with alt text"
    )
    word_count: int = Field(default=0, description="Total word count")
    reading_time_minutes: int = Field(
        default=0, description="Estimated reading time"
    )

    @field_validator('word_count', 'reading_time_minutes')
    @classmethod
    def validate_non_negative_integers(cls, v: int) -> int:
        """Validate counts are non-negative."""
        if v < 0:
            raise ValueError("Count cannot be negative")
        return v

    def calculate_reading_time(self) -> None:
        """Calculate estimated reading time based on word count."""
        # Average reading speed: 200 words per minute
        self.reading_time_minutes = max(1, self.word_count // 200)

    def add_section(self, heading: str, content: str) -> None:
        """Add a document section."""
        if heading.strip() and content.strip():
            self.sections[heading.strip()] = content.strip()

    def add_code_block(self, language: str, code: str) -> None:
        """Add a code block with language information."""
        if code.strip():
            self.code_blocks = self.code_blocks + [{
                "language": language.strip() if language else "text",
                "code": code.strip()
            }]

    def add_link(self, url: str, title: str = "", link_type: str = "external") -> None:
        """Add a link reference."""
        if url.strip():
            self.links = self.links + [{
                "url": url.strip(),
                "title": title.strip(),
                "type": link_type
            }]


class KnowledgeDocument(ODCSBaseModel):
    """Knowledge base document with content, metadata, and embedding fields."""

    model_config = ConfigDict(
        extra="forbid",
        validate_assignment=True,
        str_strip_whitespace=True,
        use_enum_values=True,
        validate_default=True,
        frozen=False,
        # Allow computed fields to be included in serialization but ignored during validation
        ignored_types=(property,)
    )

    id: str = Field(..., description="Unique document identifier")
    content: str = Field(..., description="Document content")
    document_type: DocumentType = Field(..., description="Document classification")
    content_format: ContentFormat = Field(
        default=ContentFormat.MARKDOWN, description="Content format"
    )
    metadata: DocumentMetadata = Field(..., description="Document metadata")
    content_index: ContentIndex = Field(
        default_factory=ContentIndex, description="Content indexing structure"
    )
    embedding: Optional[list[float]] = Field(
        None, description="Vector embedding for semantic search"
    )
    versions: list[DocumentVersion] = Field(
        default_factory=list, description="Version history"
    )
    created_at: datetime = Field(
        default_factory=datetime.now, description="Creation timestamp"
    )
    updated_at: Optional[datetime] = Field(None, description="Last update timestamp")
    is_active: bool = Field(default=True, description="Whether document is active")
    access_count: int = Field(default=0, description="Number of times accessed")
    last_accessed: Optional[datetime] = Field(None, description="Last access time")
    
    @field_validator('id')
    @classmethod
    def validate_id(cls, v: str) -> str:
        """Validate document ID is not empty."""
        if not v or not v.strip():
            raise ValueError("Document ID cannot be empty")
        return v.strip()

    @field_validator('content')
    @classmethod
    def validate_content(cls, v: str) -> str:
        """Validate content is not empty."""
        if not v or not v.strip():
            raise ValueError("Document content cannot be empty")
        return v

    @field_validator('embedding')
    @classmethod
    def validate_embedding(cls, v: Optional[list[float]]) -> Optional[list[float]]:
        """Validate embedding dimensions if provided."""
        if v is not None:
            if not v:
                raise ValueError("Embedding cannot be empty list")
            # Pydantic will handle type validation automatically
        return v

    @computed_field
    @property
    def content_hash(self) -> str:
        """Generate content hash for integrity checking."""
        content_bytes = self.content.encode('utf-8')
        return hashlib.sha256(content_bytes).hexdigest()

    @computed_field
    @property
    def current_version(self) -> str:
        """Get current version identifier."""
        if not self.versions:
            return "1.0.0"
        return self.versions[-1].version
    
    def create_version(
        self,
        change_summary: str,
        created_by: str = "system",
        version: Optional[str] = None
    ) -> DocumentVersion:
        """Create a new version of the document."""
        if version is None:
            # Auto-increment version
            if not self.versions:
                version = "1.0.0"
            else:
                last_version = self.versions[-1].version
                try:
                    # Simple semantic versioning increment
                    parts = last_version.split('.')
                    if len(parts) == 3:
                        major, minor, patch = map(int, parts)
                        version = f"{major}.{minor}.{patch + 1}"
                    else:
                        version = f"{last_version}.1"
                except ValueError:
                    version = f"{last_version}.1"

        previous_version = self.current_version if self.versions else None

        new_version = DocumentVersion(
            version=version,
            change_summary=change_summary,
            content_hash=self.content_hash,
            created_by=created_by,
            previous_version=previous_version
        )

        self.versions.append(new_version)
        self.updated_at = datetime.now()

        return new_version

    def rollback_to_version(self, version: str) -> bool:
        """Rollback to a specific version (placeholder for future implementation)."""
        # This would require storing content for each version
        # For now, just check if version exists
        return any(v.version == version for v in self.versions)

    def record_access(self) -> None:
        """Record document access for analytics."""
        self.access_count += 1
        self.last_accessed = datetime.now()

    def update_content(
        self,
        new_content: str,
        change_summary: str,
        updated_by: str = "system"
    ) -> None:
        """Update document content and create new version."""
        old_content = self.content
        self.content = new_content

        # Create version record
        self.create_version(change_summary, updated_by)

        # Update content index if content changed significantly
        if old_content != new_content:
            self._update_content_index()

    def extract_metadata_from_content(self) -> None:
        """Extract metadata automatically from content."""
        # Extract headings for markdown content
        if self.content_format == ContentFormat.MARKDOWN:
            self._extract_markdown_metadata()

        # Update word count and reading time
        self.content_index.word_count = len(self.content.split())
        self.content_index.calculate_reading_time()

    def add_related_document(self, document_id: str) -> None:
        """Add a related document reference."""
        if document_id not in self.metadata.related_documents:
            self.metadata.related_documents = (
                self.metadata.related_documents + [document_id]
            )

    def set_embedding(self, embedding: list[float]) -> None:
        """Set vector embedding for semantic search."""
        if not embedding:
            raise ValueError("Embedding cannot be empty")
        if not all(isinstance(x, (int, float)) for x in embedding):
            raise ValueError("Embedding must contain only numeric values")

        self.embedding = embedding
    
    def calculate_quality_score(self) -> float:
        """Calculate content quality score based on various factors."""
        score = 0.0

        # Content length factor (0-30 points)
        word_count = self.content_index.word_count
        if word_count > 0:
            length_score = min(30.0, (word_count / 500) * 30)
            score += length_score

        # Structure factor (0-25 points)
        if self.content_index.headings:
            score += min(25.0, len(self.content_index.headings) * 5)

        # Metadata completeness (0-25 points)
        metadata_fields = [
            self.metadata.title,
            self.metadata.industry,
            self.metadata.use_case,
            bool(self.metadata.tags),
            bool(self.metadata.keywords)
        ]
        metadata_score = (sum(bool(field) for field in metadata_fields) / 5) * 25
        score += metadata_score

        # Usage factor (0-20 points)
        if self.access_count > 0:
            usage_score = min(20.0, (self.access_count / 100) * 20)
            score += usage_score

        final_score = min(100.0, score)
        # Update the metadata quality score
        self.metadata = self.metadata.model_copy(
            update={"quality_score": final_score}
        )
        return final_score

    def _update_content_index(self) -> None:
        """Update content index based on current content."""
        self.content_index = ContentIndex()

        if self.content_format == ContentFormat.MARKDOWN:
            self._index_markdown_content()
        elif self.content_format == ContentFormat.JSON:
            self._index_json_content()

        # Update word count and reading time
        self.content_index.word_count = len(self.content.split())
        self.content_index.calculate_reading_time()

    def _extract_markdown_metadata(self) -> None:
        """Extract metadata from markdown content."""
        lines = self.content.split('\n')

        # Extract title from first heading if not set
        if not self.metadata.title:
            for line in lines:
                if line.strip().startswith('# '):
                    self.metadata = self.metadata.model_copy(
                        update={"title": line.strip()[2:].strip()}
                    )
                    break

        # Extract headings
        headings = []
        for line in lines:
            stripped = line.strip()
            if stripped.startswith('#'):
                headings.append(stripped)

        self.content_index.headings = headings
    
    def _index_markdown_content(self) -> None:
        """Index markdown content structure."""
        lines = self.content.split('\n')
        current_section = ""
        current_content = []

        for line in lines:
            stripped = line.strip()

            # Handle headings
            if stripped.startswith('#'):
                # Save previous section
                if current_section and current_content:
                    self.content_index.add_section(
                        current_section,
                        '\n'.join(current_content)
                    )

                # Start new section
                current_section = stripped
                current_content = []
                self.content_index.headings.append(stripped)

            # Handle code blocks
            elif stripped.startswith('```'):
                if '```' in stripped[3:]:  # Inline code block
                    language = stripped[3:stripped.find('```', 3)]
                    code = stripped[stripped.find('```', 3) + 3:]
                    self.content_index.add_code_block(language, code)
                # Multi-line code blocks would need more complex parsing

            # Handle links
            elif '[' in stripped and '](' in stripped:
                # Simple link extraction (could be more sophisticated)
                links = re.findall(r'\[([^\]]+)\]\(([^)]+)\)', stripped)
                for title, url in links:
                    self.content_index.add_link(url, title)

            else:
                current_content.append(line)

        # Save final section
        if current_section and current_content:
            self.content_index.add_section(
                current_section,
                '\n'.join(current_content)
            )

    def _index_json_content(self) -> None:
        """Index JSON content structure."""
        try:
            data = json.loads(self.content)

            # Extract keys as sections
            if isinstance(data, dict):
                for key, value in data.items():
                    if isinstance(value, (str, int, float, bool)):
                        self.content_index.add_section(key, str(value))
                    elif isinstance(value, (list, dict)):
                        self.content_index.add_section(
                            key, json.dumps(value, indent=2)
                        )

        except json.JSONDecodeError:
            # If JSON is invalid, treat as text
            pass


class DocumentSearchResult(ODCSBaseModel):
    """Search result for knowledge base queries."""

    document: KnowledgeDocument = Field(..., description="Found document")
    relevance_score: float = Field(..., description="Search relevance score")
    confidence_level: str = Field(..., description="Confidence level")
    matched_sections: list[str] = Field(
        default_factory=list, description="Sections that matched the query"
    )
    highlighted_content: Optional[str] = Field(
        None, description="Content with search terms highlighted"
    )

    @field_validator('relevance_score')
    @classmethod
    def validate_relevance_score(cls, v: float) -> float:
        """Validate relevance score is within valid range."""
        if not 0.0 <= v <= 1.0:
            raise ValueError("Relevance score must be between 0.0 and 1.0")
        return v

    @field_validator('confidence_level')
    @classmethod
    def validate_confidence_level(cls, v: str) -> str:
        """Validate confidence level is valid."""
        valid_levels = ["high", "medium", "low"]
        if v not in valid_levels:
            raise ValueError(f"Confidence level must be one of: {valid_levels}")
        return v