"""
Local knowledge base storage implementation.

Provides concrete implementation of knowledge base storage operations for RAG system,
including document management, metadata handling, and content organization for
ODCS documentation, examples, and best practices.
"""

import json
import logging
from datetime import datetime
from typing import Any

from .base import BaseStorage, DocumentNotFoundError, KnowledgeBaseStorage, StorageError

# Set up logging
logger = logging.getLogger(__name__)


class LocalKnowledgeBaseStorage(KnowledgeBaseStorage):
    """
    Local filesystem implementation of knowledge base storage.

    Stores knowledge base documents as text files with JSON metadata,
    organized by category and type for efficient retrieval by RAG system.
    Supports document versioning and content updates.
    """

    def __init__(
        self, file_storage: BaseStorage, knowledge_base_dir: str = "knowledge_base"
    ):
        """
        Initialize the knowledge base storage.

        Args:
            file_storage: Base storage backend for file operations
            knowledge_base_dir: Directory for storing knowledge base content
        """
        self.file_storage = file_storage
        self.knowledge_base_dir = knowledge_base_dir
        self.metadata_file = f"{knowledge_base_dir}/index.json"

        # Ensure knowledge base directory exists
        self.file_storage.create_directory(knowledge_base_dir)

        # Create standard subdirectories
        self._create_standard_directories()

        # Initialize metadata file if it doesn't exist
        if not self.file_storage.exists(self.metadata_file):
            self._save_metadata({})

        logger.info(
            "LocalKnowledgeBaseStorage initialized with directory: %s",
            knowledge_base_dir,
        )

    def _create_standard_directories(self) -> None:
        """Create standard subdirectories for knowledge base organization."""
        subdirectories = [
            "documentation",
            "examples",
            "templates",
            "best_practices",
            "schemas",
            "tutorials",
        ]

        for subdir in subdirectories:
            subdir_path = f"{self.knowledge_base_dir}/{subdir}"
            self.file_storage.create_directory(subdir_path)

    def _get_document_path(self, document_id: str, category: str | None = None) -> str:
        """
        Get the file path for a document.

        Args:
            document_id: Document identifier
            category: Optional category for organization

        Returns:
            Document file path
        """
        # Sanitize document_id for filesystem
        safe_id = document_id.replace("/", "_").replace("\\", "_")

        if category:
            return f"{self.knowledge_base_dir}/{category}/{safe_id}.md"
        return f"{self.knowledge_base_dir}/{safe_id}.md"

    def _load_metadata(self) -> dict[str, Any]:
        """Load knowledge base metadata index."""
        try:
            if self.file_storage.exists(self.metadata_file):
                content = self.file_storage.read_text(self.metadata_file)
                return json.loads(content)
            return {
                "documents": {},
                "categories": {},
                "last_updated": datetime.now().isoformat(),
            }
        except Exception as exc:
            logger.error("Failed to load knowledge base metadata: %s", exc)
            return {
                "documents": {},
                "categories": {},
                "last_updated": datetime.now().isoformat(),
            }

    def _save_metadata(self, metadata: dict[str, Any]) -> None:
        """Save knowledge base metadata index."""
        try:
            metadata["last_updated"] = datetime.now().isoformat()
            content = json.dumps(metadata, indent=2, default=str)
            self.file_storage.write_text(self.metadata_file, content)
        except Exception as exc:
            logger.error("Failed to save knowledge base metadata: %s", exc)
            raise StorageError(
                f"Failed to save knowledge base metadata: {exc}"
            ) from exc

    def save_document(
        self, document_id: str, content: str, metadata: dict[str, Any]
    ) -> None:
        """
        Save a document to the knowledge base.

        Args:
            document_id: Unique document identifier
            content: Document content
            metadata: Document metadata including title, category, tags, etc.

        Raises:
            StorageError: If save operation fails
        """
        if not document_id or not isinstance(document_id, str):
            raise StorageError("Document ID must be a non-empty string")

        if not isinstance(content, str):
            raise StorageError("Document content must be a string")

        if not isinstance(metadata, dict):
            raise StorageError("Document metadata must be a dictionary")

        try:
            # Validate required metadata fields
            if not metadata.get("title"):
                metadata["title"] = document_id

            if not metadata.get("category"):
                metadata["category"] = "documentation"

            # Ensure category directory exists
            category = metadata["category"]
            category_dir = f"{self.knowledge_base_dir}/{category}"
            self.file_storage.create_directory(category_dir)

            # Save document content
            file_path = self._get_document_path(document_id, category)
            self.file_storage.write_text(file_path, content)

            # Update metadata
            self._update_document_metadata(document_id, content, metadata)

            logger.info("Saved document %s to %s", document_id, file_path)

        except StorageError:
            raise
        except Exception as exc:
            logger.error("Failed to save document %s: %s", document_id, exc)
            raise StorageError(f"Failed to save document {document_id}: {exc}") from exc

    def load_document(self, document_id: str) -> dict[str, Any]:
        """
        Load a document from the knowledge base.

        Args:
            document_id: Document identifier

        Returns:
            Document data with content and metadata

        Raises:
            DocumentNotFoundError: If document not found
            StorageError: If load operation fails
        """
        if not document_id or not isinstance(document_id, str):
            raise StorageError("Document ID must be a non-empty string")

        try:
            # Load metadata to find document
            kb_metadata = self._load_metadata()

            if document_id not in kb_metadata.get("documents", {}):
                raise DocumentNotFoundError(f"Document not found: {document_id}")

            doc_metadata = kb_metadata["documents"][document_id]
            file_path = doc_metadata.get("file_path")

            if not file_path or not self.file_storage.exists(file_path):
                # Try to find document in standard locations
                found_path = None
                categories = [
                    "documentation",
                    "examples",
                    "templates",
                    "best_practices",
                    "schemas",
                    "tutorials",
                ]
                for category in categories:
                    potential_path = self._get_document_path(document_id, category)
                    if self.file_storage.exists(potential_path):
                        found_path = potential_path
                        break

                if not found_path:
                    # Try root knowledge base directory
                    root_path = self._get_document_path(document_id)
                    if self.file_storage.exists(root_path):
                        found_path = root_path

                if not found_path:
                    raise DocumentNotFoundError(
                        f"Document file not found: {document_id}"
                    )

                file_path = found_path

            # Load document content
            content = self.file_storage.read_text(file_path)

            # Return document with content and metadata
            document_data = {
                "document_id": document_id,
                "content": content,
                "metadata": doc_metadata,
            }

            logger.info("Loaded document %s from %s", document_id, file_path)
            return document_data

        except DocumentNotFoundError:
            raise
        except Exception as exc:
            logger.error("Failed to load document %s: %s", document_id, exc)
            raise StorageError(f"Failed to load document {document_id}: {exc}") from exc

    def list_documents(self) -> list[dict[str, Any]]:
        """
        List all documents in the knowledge base.

        Returns:
            List of document metadata dictionaries

        Raises:
            StorageError: If list operation fails
        """
        try:
            kb_metadata = self._load_metadata()
            documents = list(kb_metadata.get("documents", {}).values())

            # Sort by category, then by title
            documents.sort(key=lambda d: (d.get("category", ""), d.get("title", "")))

            logger.info("Listed %d documents from knowledge base", len(documents))
            return documents

        except Exception as exc:
            logger.error("Failed to list documents: %s", exc)
            raise StorageError(f"Failed to list documents: {exc}") from exc

    def delete_document(self, document_id: str) -> None:
        """
        Delete a document from the knowledge base.

        Args:
            document_id: Document identifier

        Raises:
            DocumentNotFoundError: If document not found
            StorageError: If delete operation fails
        """
        if not document_id or not isinstance(document_id, str):
            raise StorageError("Document ID must be a non-empty string")

        try:
            # Load metadata to find document
            kb_metadata = self._load_metadata()

            if document_id not in kb_metadata.get("documents", {}):
                raise DocumentNotFoundError(f"Document not found: {document_id}")

            doc_metadata = kb_metadata["documents"][document_id]
            file_path = doc_metadata.get("file_path")

            # Delete document file
            if file_path and self.file_storage.exists(file_path):
                self.file_storage.delete(file_path)
                logger.info("Deleted document file: %s", file_path)

            # Remove from metadata
            category = doc_metadata.get("category")
            del kb_metadata["documents"][document_id]

            # Update category statistics
            if category and "categories" in kb_metadata:
                category_docs = [
                    doc
                    for doc in kb_metadata["documents"].values()
                    if doc.get("category") == category
                ]
                if category_docs:
                    kb_metadata["categories"][category] = {
                        "document_count": len(category_docs),
                        "total_words": sum(
                            doc.get("content_stats", {}).get("word_count", 0)
                            for doc in category_docs
                        ),
                    }
                else:
                    # Remove empty category
                    del kb_metadata["categories"][category]

            self._save_metadata(kb_metadata)

            logger.info("Deleted document %s from knowledge base", document_id)

        except DocumentNotFoundError:
            raise
        except Exception as exc:
            logger.error("Failed to delete document %s: %s", document_id, exc)
            raise StorageError(
                f"Failed to delete document {document_id}: {exc}"
            ) from exc

    def update_document(
        self,
        document_id: str,
        content: str | None = None,
        metadata: dict[str, Any] | None = None,
    ) -> None:
        """
        Update a document in the knowledge base.

        Args:
            document_id: Document identifier
            content: New content (if provided)
            metadata: New metadata (if provided)

        Raises:
            DocumentNotFoundError: If document not found
            StorageError: If update operation fails
        """
        if not document_id or not isinstance(document_id, str):
            raise StorageError("Document ID must be a non-empty string")

        if content is None and metadata is None:
            raise StorageError("Either content or metadata must be provided for update")

        try:
            # Load existing document
            existing_doc = self.load_document(document_id)
            existing_content = existing_doc["content"]
            existing_metadata = existing_doc["metadata"]

            # Use new content if provided, otherwise keep existing
            final_content = content if content is not None else existing_content

            # Merge metadata if provided
            final_metadata = existing_metadata.copy()
            if metadata:
                # Update metadata while preserving system fields
                system_fields = [
                    "created_at",
                    "document_id",
                    "file_path",
                    "content_stats",
                ]
                for key, value in metadata.items():
                    if key not in system_fields:
                        final_metadata[key] = value

            # Check if category changed - may need to move file
            old_category = existing_metadata.get("category")
            new_category = final_metadata.get("category")

            if old_category != new_category and new_category:
                # Delete old file
                old_file_path = existing_metadata.get("file_path")
                if old_file_path and self.file_storage.exists(old_file_path):
                    self.file_storage.delete(old_file_path)

                # Update category in metadata for new path calculation
                final_metadata["category"] = new_category

            # Save updated document (this will create new file if category changed)
            self.save_document(document_id, final_content, final_metadata)

            logger.info("Updated document %s", document_id)

        except DocumentNotFoundError:
            raise
        except Exception as exc:
            logger.error("Failed to update document %s: %s", document_id, exc)
            raise StorageError(
                f"Failed to update document {document_id}: {exc}"
            ) from exc

    def _update_document_metadata(
        self, document_id: str, content: str, metadata: dict[str, Any]
    ) -> None:
        """
        Update metadata for a document.

        Args:
            document_id: Document identifier
            content: Document content (for statistics)
            metadata: Document metadata
        """
        kb_metadata = self._load_metadata()

        # Ensure documents section exists
        if "documents" not in kb_metadata:
            kb_metadata["documents"] = {}

        # Calculate content statistics
        content_stats = {
            "character_count": len(content),
            "word_count": len(content.split()),
            "line_count": len(content.splitlines()),
        }

        # Build document metadata
        doc_metadata = {
            "document_id": document_id,
            "title": metadata.get("title", document_id),
            "description": metadata.get("description", ""),
            "category": metadata.get("category", "documentation"),
            "tags": metadata.get("tags", []),
            "author": metadata.get("author", "system"),
            "source": metadata.get("source", ""),
            "content_type": metadata.get("content_type", "markdown"),
            "language": metadata.get("language", "en"),
            "created_at": kb_metadata["documents"]
            .get(document_id, {})
            .get("created_at", datetime.now().isoformat()),
            "updated_at": datetime.now().isoformat(),
            "version": metadata.get("version", "1.0"),
            "file_path": self._get_document_path(document_id, metadata.get("category")),
            "content_stats": content_stats,
        }

        kb_metadata["documents"][document_id] = doc_metadata

        # Update category statistics
        if "categories" not in kb_metadata:
            kb_metadata["categories"] = {}

        category = doc_metadata["category"]
        if category not in kb_metadata["categories"]:
            kb_metadata["categories"][category] = {
                "document_count": 0,
                "total_words": 0,
            }

        # Recalculate category statistics
        category_docs = [
            doc
            for doc in kb_metadata["documents"].values()
            if doc.get("category") == category
        ]
        kb_metadata["categories"][category] = {
            "document_count": len(category_docs),
            "total_words": sum(
                doc.get("content_stats", {}).get("word_count", 0)
                for doc in category_docs
            ),
        }

        self._save_metadata(kb_metadata)


__all__ = ["LocalKnowledgeBaseStorage"]
