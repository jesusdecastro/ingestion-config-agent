"""
Knowledge base management for document storage and retrieval.

Provides centralized knowledge repository management with content organization,
indexing, and metadata-driven filtering capabilities.
"""

import json
import logging
import re
from datetime import datetime
from pathlib import Path
from typing import Any

from ..storage.base import StorageError
from .models import ContentFormat, DocumentType, KnowledgeDocument

logger = logging.getLogger(__name__)


class KnowledgeBaseError(Exception):
    """Base exception for knowledge base operations."""


class DocumentNotFoundError(KnowledgeBaseError):
    """Raised when a document is not found."""


class ContentIndexer:
    """Handles document indexing and metadata extraction."""

    def __init__(self):
        """Initialize content indexer."""
        self._stop_words = {
            "a",
            "an",
            "and",
            "are",
            "as",
            "at",
            "be",
            "by",
            "for",
            "from",
            "has",
            "he",
            "in",
            "is",
            "it",
            "its",
            "of",
            "on",
            "that",
            "to",
            "was",
            "will",
            "with",
            "this",
            "but",
            "they",
            "have",
            "had",
            "what",
            "said",
            "each",
            "which",
            "she",
            "do",
            "how",
            "their",
        }

    def index_document(self, document: KnowledgeDocument) -> None:
        """Create searchable index for document."""
        try:
            # Update content index
            document._update_content_index()  # pylint: disable=protected-access

            # Extract metadata from content
            document.extract_metadata_from_content()

            # Extract keywords
            self._extract_keywords(document)

            # Calculate quality score
            document.calculate_quality_score()

            logger.info("Indexed document: %s", document.id)

        except Exception as exc:
            logger.error("Failed to index document %s: %s", document.id, exc)
            raise KnowledgeBaseError(f"Document indexing failed: {exc}") from exc

    def extract_metadata(
        self, content: str, content_format: ContentFormat
    ) -> dict[str, Any]:
        """Extract relevant metadata from document content."""
        metadata = {
            "word_count": len(content.split()),
            "character_count": len(content),
            "line_count": len(content.split("\n")),
            "keywords": [],
            "headings": [],
            "links": [],
        }

        try:
            if content_format == ContentFormat.MARKDOWN:
                metadata.update(self._extract_markdown_metadata(content))
            elif content_format == ContentFormat.JSON:
                metadata.update(self._extract_json_metadata(content))

            # Extract keywords from content
            metadata["keywords"] = self._extract_keywords_from_text(content)

        except (ValueError, TypeError, AttributeError) as exc:
            logger.warning("Failed to extract metadata: %s", exc)

        return metadata

    def _extract_keywords(self, document: KnowledgeDocument) -> None:
        """Extract keywords from document content."""
        keywords = self._extract_keywords_from_text(document.content)

        # Add to document metadata
        for keyword in keywords:
            document.metadata.add_keyword(keyword)

    def _extract_keywords_from_text(
        self, text: str, max_keywords: int = 20
    ) -> list[str]:
        """Extract keywords from text content."""
        # Simple keyword extraction (could be enhanced with NLP)
        words = text.lower().split()

        # Filter out stop words and short words
        filtered_words = [
            word.strip('.,!?;:"()[]{}')
            for word in words
            if len(word) > 3 and word not in self._stop_words
        ]

        # Count word frequency
        word_freq = {}
        for word in filtered_words:
            word_freq[word] = word_freq.get(word, 0) + 1

        # Sort by frequency and return top keywords
        sorted_words = sorted(word_freq.items(), key=lambda x: x[1], reverse=True)
        return [word for word, _ in sorted_words[:max_keywords]]

    def _extract_markdown_metadata(self, content: str) -> dict[str, Any]:
        """Extract metadata from markdown content."""
        lines = content.split("\n")
        metadata = {"headings": [], "links": [], "code_blocks": 0}

        for line in lines:
            stripped = line.strip()

            # Extract headings
            if stripped.startswith("#"):
                metadata["headings"].append(stripped)

            # Count code blocks
            elif stripped.startswith("```") and not stripped.endswith("```"):
                metadata["code_blocks"] += 1

            # Extract links
            elif "[" in stripped and "](" in stripped:
                links = re.findall(r"\[([^\]]+)\]\(([^)]+)\)", stripped)
                metadata["links"].extend(
                    [{"title": title, "url": url} for title, url in links]
                )

        return metadata

    def _extract_json_metadata(self, content: str) -> dict[str, Any]:
        """Extract metadata from JSON content."""
        metadata = {"json_keys": [], "nested_levels": 0}

        try:
            data = json.loads(content)

            if isinstance(data, dict):
                metadata["json_keys"] = list(data.keys())
                metadata["nested_levels"] = self._calculate_json_depth(data)

        except (ValueError, TypeError, json.JSONDecodeError):
            pass

        return metadata

    def _calculate_json_depth(self, obj: Any, current_depth: int = 0) -> int:
        """Calculate maximum depth of nested JSON structure."""
        if isinstance(obj, dict):
            if not obj:
                return current_depth
            return max(
                self._calculate_json_depth(value, current_depth + 1)
                for value in obj.values()
            )
        if isinstance(obj, list):
            if not obj:
                return current_depth
            return max(
                self._calculate_json_depth(item, current_depth + 1) for item in obj
            )
        return current_depth


class KnowledgeBase:
    """Central knowledge repository manager."""

    def __init__(self, storage_path: Path | None = None):
        """Initialize knowledge base with optional storage path."""
        self.storage_path = storage_path or Path("data/knowledge_base")
        self.storage_path.mkdir(parents=True, exist_ok=True)

        self._documents: dict[str, KnowledgeDocument] = {}
        self._indexer = ContentIndexer()
        self._category_index: dict[str, list[str]] = {}
        self._tag_index: dict[str, list[str]] = {}
        self._type_index: dict[str, list[str]] = {}
        self._last_sync_time: datetime | None = None

        # Load existing documents on initialization
        self._load_existing_documents()

        logger.info("KnowledgeBase initialized with storage: %s", self.storage_path)

    def add_document(self, document: KnowledgeDocument) -> None:
        """Add document to knowledge base with indexing."""
        try:
            # Index the document
            self._indexer.index_document(document)

            # Store in memory
            self._documents[document.id] = document

            # Update indexes
            self._update_indexes(document)

            # Persist to storage
            self._save_document(document)

            logger.info("Added document to knowledge base: %s", document.id)

        except (OSError, ValueError, TypeError) as exc:
            logger.error("Failed to add document %s: %s", document.id, exc)
            raise KnowledgeBaseError(f"Failed to add document: {exc}") from exc

    def get_document(self, document_id: str) -> KnowledgeDocument:
        """Retrieve document by ID."""
        if document_id in self._documents:
            document = self._documents[document_id]
            document.record_access()
            return document

        # Try to load from storage
        try:
            document = self._load_document(document_id)
            self._documents[document_id] = document
            document.record_access()
            return document
        except Exception as exc:
            logger.error("Failed to get document %s: %s", document_id, exc)
            raise DocumentNotFoundError(f"Document not found: {document_id}") from exc

    def update_document(
        self, doc_id: str, updated_content: str, change_summary: str
    ) -> None:
        """Update existing document and re-index."""
        try:
            document = self.get_document(doc_id)

            # Update content and create version
            document.update_content(updated_content, change_summary)

            # Re-index document
            self._indexer.index_document(document)

            # Update indexes
            self._update_indexes(document)

            # Persist changes
            self._save_document(document)

            logger.info("Updated document: %s", doc_id)

        except DocumentNotFoundError:
            # Re-raise DocumentNotFoundError as-is
            raise
        except (OSError, ValueError, TypeError) as exc:
            logger.error("Failed to update document %s: %s", doc_id, exc)
            raise KnowledgeBaseError(f"Failed to update document: {exc}") from exc

    def delete_document(self, document_id: str) -> None:
        """Delete document from knowledge base."""
        try:
            # Remove from memory
            if document_id in self._documents:
                document = self._documents[document_id]
                del self._documents[document_id]

                # Update indexes
                self._remove_from_indexes(document)

            # Remove from storage
            self._delete_document_file(document_id)

            logger.info("Deleted document: %s", document_id)

        except (OSError, ValueError, TypeError) as exc:
            logger.error("Failed to delete document %s: %s", document_id, exc)
            raise KnowledgeBaseError(f"Failed to delete document: {exc}") from exc

    def get_content_by_category(self, category: str) -> list[KnowledgeDocument]:
        """Retrieve content filtered by category."""
        try:
            document_ids = self._category_index.get(category, [])
            documents = []

            for doc_id in document_ids:
                try:
                    document = self.get_document(doc_id)
                    if document.is_active:
                        documents.append(document)
                except DocumentNotFoundError:
                    # Remove stale reference
                    self._category_index[category].remove(doc_id)

            # Sort by quality score and access count
            documents.sort(
                key=lambda d: (d.metadata.quality_score, d.access_count), reverse=True
            )

            logger.info(
                "Retrieved %d documents for category: %s", len(documents), category
            )
            return documents

        except (ValueError, TypeError, AttributeError) as exc:
            logger.error("Failed to get content by category %s: %s", category, exc)
            return []

    def get_documents_by_type(
        self, document_type: DocumentType
    ) -> list[KnowledgeDocument]:
        """Retrieve documents filtered by type."""
        try:
            type_key = (
                document_type.value
                if hasattr(document_type, "value")
                else str(document_type)
            )
            document_ids = self._type_index.get(type_key, [])
            documents = []

            for doc_id in document_ids:
                try:
                    document = self.get_document(doc_id)
                    if document.is_active:
                        documents.append(document)
                except DocumentNotFoundError:
                    # Remove stale reference
                    self._type_index[type_key].remove(doc_id)

            # Sort by quality and recency
            documents.sort(
                key=lambda d: (d.metadata.quality_score, d.updated_at or d.created_at),
                reverse=True,
            )

            logger.info(
                "Retrieved %d documents of type: %s", len(documents), document_type
            )
            return documents

        except (ValueError, TypeError, AttributeError) as exc:
            logger.error("Failed to get documents by type %s: %s", document_type, exc)
            return []

    def search_by_tags(self, tags: list[str]) -> list[KnowledgeDocument]:
        """Search documents by tags."""
        try:
            matching_doc_ids = set()

            for tag in tags:
                tag_lower = tag.lower()
                if tag_lower in self._tag_index:
                    matching_doc_ids.update(self._tag_index[tag_lower])

            documents = []
            for doc_id in matching_doc_ids:
                try:
                    document = self.get_document(doc_id)
                    if document.is_active:
                        documents.append(document)
                except DocumentNotFoundError:
                    continue

            # Sort by relevance (number of matching tags)
            def tag_relevance(doc: KnowledgeDocument) -> int:
                return sum(1 for tag in tags if tag.lower() in doc.metadata.tags)

            documents.sort(key=tag_relevance, reverse=True)

            logger.info("Found %d documents matching tags: %s", len(documents), tags)
            return documents

        except (ValueError, TypeError, AttributeError) as exc:
            logger.error("Failed to search by tags %s: %s", tags, exc)
            return []

    def bulk_add_documents(self, documents: list[KnowledgeDocument]) -> dict[str, bool]:
        """Add multiple documents efficiently with batch processing."""
        results = {}
        successful_docs = []

        for document in documents:
            try:
                # Index the document
                self._indexer.index_document(document)
                successful_docs.append(document)
                results[document.id] = True
            except Exception as exc:
                logger.error("Failed to index document %s: %s", document.id, exc)
                results[document.id] = False

        # Batch update memory and indexes
        for document in successful_docs:
            self._documents[document.id] = document
            self._update_indexes(document)

        # Batch persist to storage
        for document in successful_docs:
            try:
                self._save_document(document)
            except Exception as exc:
                logger.error("Failed to save document %s: %s", document.id, exc)
                results[document.id] = False

        logger.info(
            "Bulk added %d/%d documents successfully",
            sum(results.values()),
            len(documents),
        )
        return results

    def synchronize_with_storage(self) -> dict[str, Any]:
        """Synchronize knowledge base with storage and return sync report."""
        sync_report = {
            "sync_time": datetime.now(),
            "documents_loaded": 0,
            "documents_updated": 0,
            "documents_removed": 0,
            "errors": [],
        }

        try:
            # Get all document files in storage
            storage_files = set()
            if self.storage_path.exists():
                storage_files = {
                    f.stem for f in self.storage_path.glob("*.json") if f.is_file()
                }

            # Load new documents from storage
            memory_docs = set(self._documents.keys())
            new_docs = storage_files - memory_docs

            for doc_id in new_docs:
                try:
                    document = self._load_document(doc_id)
                    self._documents[doc_id] = document
                    self._update_indexes(document)
                    sync_report["documents_loaded"] += 1
                except Exception as exc:
                    sync_report["errors"].append(f"Failed to load {doc_id}: {exc}")

            # Remove documents that no longer exist in storage
            removed_docs = memory_docs - storage_files
            for doc_id in removed_docs:
                if doc_id in self._documents:
                    document = self._documents[doc_id]
                    del self._documents[doc_id]
                    self._remove_from_indexes(document)
                    sync_report["documents_removed"] += 1

            # Update sync time
            self._last_sync_time = sync_report["sync_time"]

            logger.info(
                "Synchronized knowledge base: %d loaded, %d removed, %d errors",
                sync_report["documents_loaded"],
                sync_report["documents_removed"],
                len(sync_report["errors"]),
            )

        except (OSError, ValueError, TypeError) as exc:
            logger.error("Failed to synchronize with storage: %s", exc)
            sync_report["errors"].append(f"Sync failed: {exc}")

        return sync_report

    def get_document_count(self) -> int:
        """Get total number of active documents."""
        return sum(1 for doc in self._documents.values() if doc.is_active)

    def get_statistics(self) -> dict[str, Any]:
        """Get knowledge base statistics."""
        active_docs = [doc for doc in self._documents.values() if doc.is_active]

        if not active_docs:
            return {
                "total_documents": 0,
                "document_types": {},
                "average_quality_score": 0.0,
                "total_access_count": 0,
                "categories": 0,
                "tags": 0,
                "last_sync_time": self._last_sync_time,
            }

        # Calculate statistics
        type_counts = {}
        for doc in active_docs:
            doc_type = (
                doc.document_type.value
                if hasattr(doc.document_type, "value")
                else str(doc.document_type)
            )
            type_counts[doc_type] = type_counts.get(doc_type, 0) + 1

        avg_quality = sum(doc.metadata.quality_score for doc in active_docs) / len(
            active_docs
        )
        total_access = sum(doc.access_count for doc in active_docs)

        return {
            "total_documents": len(active_docs),
            "document_types": type_counts,
            "average_quality_score": round(avg_quality, 2),
            "total_access_count": total_access,
            "categories": len(self._category_index),
            "tags": len(self._tag_index),
            "last_sync_time": self._last_sync_time,
        }

    def _load_existing_documents(self) -> None:
        """Load existing documents from storage on initialization."""
        if not self.storage_path.exists():
            return

        try:
            # Handle special files: documents.json and index.json
            documents_file = self.storage_path / "documents.json"
            if documents_file.exists():
                try:
                    self._load_documents_collection(documents_file)
                except Exception as exc:
                    logger.warning("Failed to load documents collection: %s", exc)

            # Load individual document files (skip special files)
            for doc_file in self.storage_path.glob("*.json"):
                if doc_file.is_file() and doc_file.name not in [
                    "documents.json",
                    "index.json",
                ]:
                    try:
                        document = self._load_document(doc_file.stem)
                        self._documents[document.id] = document
                        self._update_indexes(document)
                    except Exception as exc:
                        logger.warning(
                            "Failed to load document %s: %s", doc_file.stem, exc
                        )

            logger.info("Loaded %d documents from storage", len(self._documents))

        except (OSError, ValueError, TypeError) as exc:
            logger.error("Failed to load existing documents: %s", exc)

    def _update_indexes(self, document: KnowledgeDocument) -> None:
        """Update all indexes with document."""
        self._update_category_index(document)
        self._update_tag_index(document)
        self._update_type_index(document)

    def _remove_from_indexes(self, document: KnowledgeDocument) -> None:
        """Remove document from all indexes."""
        self._remove_from_category_index(document)
        self._remove_from_tag_index(document)
        self._remove_from_type_index(document)

    def _update_category_index(self, document: KnowledgeDocument) -> None:
        """Update category index with document."""
        for category in document.metadata.category_path:
            if category not in self._category_index:
                self._category_index[category] = []

            if document.id not in self._category_index[category]:
                self._category_index[category].append(document.id)

    def _update_tag_index(self, document: KnowledgeDocument) -> None:
        """Update tag index with document."""
        for tag in document.metadata.tags:
            if tag not in self._tag_index:
                self._tag_index[tag] = []

            if document.id not in self._tag_index[tag]:
                self._tag_index[tag].append(document.id)

    def _update_type_index(self, document: KnowledgeDocument) -> None:
        """Update type index with document."""
        doc_type = (
            document.document_type.value
            if hasattr(document.document_type, "value")
            else str(document.document_type)
        )

        if doc_type not in self._type_index:
            self._type_index[doc_type] = []

        if document.id not in self._type_index[doc_type]:
            self._type_index[doc_type].append(document.id)

    def _remove_from_category_index(self, document: KnowledgeDocument) -> None:
        """Remove document from category index."""
        for category in document.metadata.category_path:
            if category in self._category_index:
                if document.id in self._category_index[category]:
                    self._category_index[category].remove(document.id)

                # Clean up empty categories
                if not self._category_index[category]:
                    del self._category_index[category]

    def _remove_from_tag_index(self, document: KnowledgeDocument) -> None:
        """Remove document from tag index."""
        for tag in document.metadata.tags:
            if tag in self._tag_index:
                if document.id in self._tag_index[tag]:
                    self._tag_index[tag].remove(document.id)

                # Clean up empty tags
                if not self._tag_index[tag]:
                    del self._tag_index[tag]

    def _remove_from_type_index(self, document: KnowledgeDocument) -> None:
        """Remove document from type index."""
        doc_type = (
            document.document_type.value
            if hasattr(document.document_type, "value")
            else str(document.document_type)
        )

        if doc_type in self._type_index:
            if document.id in self._type_index[doc_type]:
                self._type_index[doc_type].remove(document.id)

            # Clean up empty types
            if not self._type_index[doc_type]:
                del self._type_index[doc_type]

    def _save_document(self, document: KnowledgeDocument) -> None:
        """Persist document to storage."""
        try:
            doc_file = self.storage_path / f"{document.id}.json"
            with open(doc_file, "w", encoding="utf-8") as f:
                # Exclude computed fields from serialization
                f.write(
                    document.model_dump_json(
                        indent=2, exclude={"content_hash", "current_version"}
                    )
                )
        except Exception as exc:
            raise StorageError(f"Failed to save document {document.id}: {exc}") from exc

    def _load_document(self, document_id: str) -> KnowledgeDocument:
        """Load document from storage."""
        try:
            doc_file = self.storage_path / f"{document_id}.json"
            if not doc_file.exists():
                raise DocumentNotFoundError(f"Document file not found: {document_id}")

            with open(doc_file, encoding="utf-8") as f:
                data = f.read()

            return KnowledgeDocument.model_validate_json(data)

        except Exception as exc:
            raise StorageError(f"Failed to load document {document_id}: {exc}") from exc

    def _delete_document_file(self, document_id: str) -> None:
        """Delete document file from storage."""
        try:
            doc_file = self.storage_path / f"{document_id}.json"
            if doc_file.exists():
                doc_file.unlink()
        except (OSError, PermissionError) as exc:
            logger.warning("Failed to delete document file %s: %s", document_id, exc)

    def _load_documents_collection(self, file_path: Path) -> None:
        """Load documents from a collection file (documents.json).

        :param file_path: Path to the documents collection file
        """
        try:
            with open(file_path, encoding="utf-8") as f:
                data = json.load(f)

            # Handle both list format and dict with 'documents' key
            if isinstance(data, list):
                documents_data = data
            elif isinstance(data, dict) and "documents" in data:
                documents_data = data["documents"]
            else:
                logger.warning("Invalid documents collection format in %s", file_path)
                return

            # Load each document
            for doc_data in documents_data:
                try:
                    document = KnowledgeDocument.model_validate(doc_data)
                    self._documents[document.id] = document
                    self._update_indexes(document)
                except Exception as exc:
                    logger.warning("Failed to validate document in collection: %s", exc)

            logger.info("Loaded %d documents from collection file", len(documents_data))

        except (OSError, json.JSONDecodeError) as exc:
            logger.error("Failed to load documents collection: %s", exc)
            raise StorageError(f"Failed to load documents collection: {exc}") from exc
