"""Knowledge base models for document management and ingestion."""

from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Optional

from pydantic import BaseModel, Field


class IngestionStatus(str, Enum):
    """Document ingestion status."""

    NOT_INGESTED = "not_ingested"
    INGESTED = "ingested"
    FAILED = "failed"
    PROCESSING = "processing"


class DocumentType(str, Enum):
    """Document type classification."""

    MARKDOWN = "markdown"
    TEXT = "text"
    PDF = "pdf"
    JSON = "json"
    YAML = "yaml"


class KnowledgeDocument(BaseModel):
    """Knowledge base document metadata."""

    id: str = Field(..., description="Unique document identifier")
    title: str = Field(..., description="Document title")
    file_path: str = Field(..., description="Relative path to document")
    document_type: DocumentType = Field(..., description="Document type")
    content: Optional[str] = Field(None, description="Document content")
    size_bytes: int = Field(..., description="File size in bytes")
    created_at: datetime = Field(
        default_factory=datetime.now, description="Creation timestamp"
    )
    updated_at: datetime = Field(
        default_factory=datetime.now, description="Last update timestamp"
    )
    ingestion_status: IngestionStatus = Field(
        default=IngestionStatus.NOT_INGESTED, description="Ingestion status"
    )
    ingested_at: Optional[datetime] = Field(
        None, description="Ingestion timestamp"
    )
    ingestion_error: Optional[str] = Field(
        None, description="Ingestion error message"
    )
    tags: list[str] = Field(default_factory=list, description="Document tags")
    category: Optional[str] = Field(None, description="Document category")


class KnowledgeBaseConfig(BaseModel):
    """Knowledge base configuration."""

    storage_path: str = Field(
        default="data/knowledge_base/custom",
        description="Path where documents are stored",
    )
    auto_ingest: bool = Field(
        default=False, description="Auto-ingest new documents"
    )
    max_file_size_mb: int = Field(
        default=10, description="Maximum file size in MB"
    )


class DocumentUploadRequest(BaseModel):
    """Document upload request."""

    title: str = Field(..., description="Document title")
    content: str = Field(..., description="Document content")
    document_type: DocumentType = Field(
        default=DocumentType.MARKDOWN, description="Document type"
    )
    tags: list[str] = Field(default_factory=list, description="Document tags")
    category: Optional[str] = Field(None, description="Document category")


class DocumentIngestRequest(BaseModel):
    """Document ingestion request."""

    document_ids: list[str] = Field(..., description="Document IDs to ingest")


class DocumentIngestResponse(BaseModel):
    """Document ingestion response."""

    success: bool = Field(..., description="Ingestion success status")
    ingested_count: int = Field(..., description="Number of documents ingested")
    failed_count: int = Field(..., description="Number of failed ingestions")
    errors: list[dict[str, str]] = Field(
        default_factory=list, description="Ingestion errors"
    )


class KnowledgeBaseStats(BaseModel):
    """Knowledge base statistics."""

    total_documents: int = Field(..., description="Total documents")
    ingested_documents: int = Field(..., description="Ingested documents")
    not_ingested_documents: int = Field(..., description="Not ingested documents")
    failed_documents: int = Field(..., description="Failed documents")
    processing_documents: int = Field(..., description="Processing documents")
    total_size_mb: float = Field(..., description="Total size in MB")
    storage_path: str = Field(..., description="Storage path")
