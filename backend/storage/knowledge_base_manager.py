"""Knowledge base document management."""

import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Optional

from ..models.knowledge_base_models import (
    DocumentType,
    IngestionStatus,
    KnowledgeBaseConfig,
    KnowledgeBaseStats,
    KnowledgeDocument,
)

logger = logging.getLogger(__name__)


class KnowledgeBaseManager:
    """Manages knowledge base documents and ingestion tracking."""

    def __init__(self, config: Optional[KnowledgeBaseConfig] = None):
        """
        Initialize knowledge base manager.

        :param config: Knowledge base configuration
        """
        self.config = config or KnowledgeBaseConfig()
        self.storage_path = Path(self.config.storage_path)
        self.index_file = self.storage_path / "index.json"
        self._ensure_storage_exists()
        self._documents: dict[str, KnowledgeDocument] = {}
        self._load_index()

    def _ensure_storage_exists(self) -> None:
        """Ensure storage directory exists."""
        self.storage_path.mkdir(parents=True, exist_ok=True)
        logger.info(f"Knowledge base storage: {self.storage_path}")

    def _load_index(self) -> None:
        """Load document index from disk."""
        if self.index_file.exists():
            try:
                with open(self.index_file, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    self._documents = {
                        doc_id: KnowledgeDocument(**doc_data)
                        for doc_id, doc_data in data.items()
                    }
                logger.info(f"Loaded {len(self._documents)} documents from index")
            except Exception as e:
                logger.error(f"Failed to load index: {e}")
                self._documents = {}
        else:
            self._documents = {}
            self._save_index()

    def _save_index(self) -> None:
        """Save document index to disk."""
        try:
            data = {
                doc_id: doc.model_dump(mode="json")
                for doc_id, doc in self._documents.items()
            }
            with open(self.index_file, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2, default=str)
            logger.debug(f"Saved index with {len(self._documents)} documents")
        except Exception as e:
            logger.error(f"Failed to save index: {e}")

    def list_documents(self) -> list[KnowledgeDocument]:
        """
        List all documents.

        :returns: List of documents
        """
        return list(self._documents.values())

    def get_document(self, document_id: str) -> Optional[KnowledgeDocument]:
        """
        Get document by ID.

        :param document_id: Document ID
        :returns: Document or None
        """
        return self._documents.get(document_id)

    def create_document(
        self,
        title: str,
        content: str,
        document_type: DocumentType = DocumentType.MARKDOWN,
        tags: Optional[list[str]] = None,
        category: Optional[str] = None,
    ) -> KnowledgeDocument:
        """
        Create new document.

        :param title: Document title
        :param content: Document content
        :param document_type: Document type
        :param tags: Document tags
        :param category: Document category
        :returns: Created document
        """
        # Generate document ID
        doc_id = self._generate_document_id(title)

        # Determine file extension
        ext_map = {
            DocumentType.MARKDOWN: ".md",
            DocumentType.TEXT: ".txt",
            DocumentType.JSON: ".json",
            DocumentType.YAML: ".yaml",
            DocumentType.PDF: ".pdf",
        }
        ext = ext_map.get(document_type, ".txt")

        # Create file path
        file_path = self.storage_path / f"{doc_id}{ext}"
        relative_path = file_path.relative_to(Path.cwd())

        # Write content to file
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(content)

        # Create document metadata
        document = KnowledgeDocument(
            id=doc_id,
            title=title,
            file_path=str(relative_path),
            document_type=document_type,
            content=content,
            size_bytes=len(content.encode("utf-8")),
            tags=tags or [],
            category=category,
            ingestion_status=IngestionStatus.NOT_INGESTED,
        )

        # Save to index
        self._documents[doc_id] = document
        self._save_index()

        logger.info(f"Created document: {doc_id} ({title})")
        return document

    def update_document(
        self,
        document_id: str,
        content: Optional[str] = None,
        title: Optional[str] = None,
        tags: Optional[list[str]] = None,
        category: Optional[str] = None,
    ) -> Optional[KnowledgeDocument]:
        """
        Update document.

        :param document_id: Document ID
        :param content: New content
        :param title: New title
        :param tags: New tags
        :param category: New category
        :returns: Updated document or None
        """
        document = self._documents.get(document_id)
        if not document:
            return None

        # Update fields
        if title:
            document.title = title
        if tags is not None:
            document.tags = tags
        if category is not None:
            document.category = category

        # Update content if provided
        if content is not None:
            file_path = Path(document.file_path)
            with open(file_path, "w", encoding="utf-8") as f:
                f.write(content)
            document.content = content
            document.size_bytes = len(content.encode("utf-8"))
            # Reset ingestion status on content change
            document.ingestion_status = IngestionStatus.NOT_INGESTED
            document.ingested_at = None

        document.updated_at = datetime.now()
        self._save_index()

        logger.info(f"Updated document: {document_id}")
        return document

    def delete_document(self, document_id: str) -> bool:
        """
        Delete document.

        :param document_id: Document ID
        :returns: Success status
        """
        document = self._documents.get(document_id)
        if not document:
            return False

        # Delete file
        try:
            file_path = Path(document.file_path)
            if file_path.exists():
                file_path.unlink()
        except Exception as e:
            logger.error(f"Failed to delete file: {e}")

        # Remove from index
        del self._documents[document_id]
        self._save_index()

        logger.info(f"Deleted document: {document_id}")
        return True

    def mark_ingested(
        self, document_id: str, success: bool = True, error: Optional[str] = None
    ) -> Optional[KnowledgeDocument]:
        """
        Mark document as ingested.

        :param document_id: Document ID
        :param success: Ingestion success
        :param error: Error message if failed
        :returns: Updated document or None
        """
        document = self._documents.get(document_id)
        if not document:
            return None

        if success:
            document.ingestion_status = IngestionStatus.INGESTED
            document.ingested_at = datetime.now()
            document.ingestion_error = None
        else:
            document.ingestion_status = IngestionStatus.FAILED
            document.ingestion_error = error

        self._save_index()
        logger.info(
            f"Marked document {document_id} as "
            f"{'ingested' if success else 'failed'}"
        )
        return document

    def mark_processing(self, document_id: str) -> Optional[KnowledgeDocument]:
        """
        Mark document as processing.

        :param document_id: Document ID
        :returns: Updated document or None
        """
        document = self._documents.get(document_id)
        if not document:
            return None

        document.ingestion_status = IngestionStatus.PROCESSING
        self._save_index()
        return document

    def get_stats(self) -> KnowledgeBaseStats:
        """
        Get knowledge base statistics.

        :returns: Statistics
        """
        documents = list(self._documents.values())
        total_size = sum(doc.size_bytes for doc in documents)

        return KnowledgeBaseStats(
            total_documents=len(documents),
            ingested_documents=sum(
                1
                for doc in documents
                if doc.ingestion_status == IngestionStatus.INGESTED
            ),
            not_ingested_documents=sum(
                1
                for doc in documents
                if doc.ingestion_status == IngestionStatus.NOT_INGESTED
            ),
            failed_documents=sum(
                1
                for doc in documents
                if doc.ingestion_status == IngestionStatus.FAILED
            ),
            processing_documents=sum(
                1
                for doc in documents
                if doc.ingestion_status == IngestionStatus.PROCESSING
            ),
            total_size_mb=total_size / (1024 * 1024),
            storage_path=str(self.storage_path),
        )

    def update_storage_path(self, new_path: str) -> None:
        """
        Update storage path.

        :param new_path: New storage path
        """
        self.config.storage_path = new_path
        self.storage_path = Path(new_path)
        self._ensure_storage_exists()
        self.index_file = self.storage_path / "index.json"
        self._load_index()
        logger.info(f"Updated storage path to: {new_path}")

    def _generate_document_id(self, title: str) -> str:
        """
        Generate unique document ID.

        :param title: Document title
        :returns: Document ID
        """
        import re
        from datetime import datetime

        # Slugify title
        slug = re.sub(r"[^\w\s-]", "", title.lower())
        slug = re.sub(r"[-\s]+", "-", slug).strip("-")

        # Add timestamp for uniqueness
        timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
        doc_id = f"{slug}-{timestamp}"

        # Ensure uniqueness
        counter = 1
        original_id = doc_id
        while doc_id in self._documents:
            doc_id = f"{original_id}-{counter}"
            counter += 1

        return doc_id
