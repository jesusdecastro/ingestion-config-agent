"""
RAG System Core - Main orchestrator for knowledge retrieval.

Provides contextual, accurate responses using ODCS documentation and examples
through integration with knowledge base and semantic search components.
"""

import logging
from pathlib import Path
from typing import Any, Optional

from ..models.base import ODCSBaseModel
from .knowledge_base import DocumentNotFoundError, KnowledgeBase
from .models import DocumentSearchResult, DocumentType, KnowledgeDocument
from .semantic_search import SemanticSearchEngine

logger = logging.getLogger(__name__)


class RAGResponse(ODCSBaseModel):
    """Response from RAG system query."""

    answer: str
    sources: list[KnowledgeDocument]
    confidence: float
    related_topics: list[str] = []
    context_used: dict[str, Any] = {}
    source_documents: list[dict[str, Any]] = []  # Metadata for document viewer


class RAGSystemError(Exception):
    """Base exception for RAG system operations."""

    pass


class RAGSystem:
    """Main RAG orchestrator for knowledge retrieval."""

    def __init__(
        self,
        knowledge_base: Optional[KnowledgeBase] = None,
        search_engine: Optional[SemanticSearchEngine] = None,
        storage_path: Optional[Path] = None,
        model_name: str = "amazon.titan-embed-text-v2:0",
        use_faiss: bool = True,
        use_bedrock_embeddings: bool = True,
        boto_session: Optional[Any] = None,
        aws_region: str = "us-east-1",
    ):
        """Initialize RAG system with knowledge base and search engine.

        :param knowledge_base: Knowledge base instance
        :param search_engine: Semantic search engine instance
        :param storage_path: Path for knowledge base storage
        :param model_name: Embedding model name
        :param use_faiss: Whether to use FAISS for vector search
        :param use_bedrock_embeddings: Use Bedrock instead of HuggingFace
        :param boto_session: Boto3 session for AWS
        :param aws_region: AWS region for Bedrock
        """
        self.storage_path = storage_path or Path("data/knowledge_base")
        self.model_name = model_name
        self.use_faiss = use_faiss
        self.use_bedrock_embeddings = use_bedrock_embeddings

        # Initialize knowledge base
        self.knowledge_base = knowledge_base or KnowledgeBase(
            storage_path=self.storage_path
        )

        # Initialize search engine
        if search_engine:
            self.search_engine = search_engine
        else:
            if use_bedrock_embeddings:
                logger.info("Initializing RAG with Bedrock embeddings: %s", model_name)
                self.search_engine = SemanticSearchEngine(
                    embedding_provider="bedrock",
                    model_name=model_name,
                    boto_session=boto_session,
                    aws_region=aws_region,
                )
            else:
                logger.info(
                    "Initializing RAG with HuggingFace embeddings: %s", model_name
                )
                self.search_engine = SemanticSearchEngine(
                    embedding_provider="huggingface",
                    model_name=model_name,
                    cache_dir=self.storage_path.parent / "models",
                )

        # Initialize FAISS store if enabled
        self.faiss_store = None
        if self.use_faiss:
            try:
                from .faiss_store import FAISSVectorStore

                faiss_path = self.storage_path / "faiss_index"
                self.faiss_store = FAISSVectorStore(
                    faiss_path, dimension=self.search_engine.embedding_dimension
                )
                logger.info(
                    "FAISS store initialized with %d vectors",
                    self.faiss_store.get_size(),
                )
            except Exception as e:
                logger.warning(
                    "Failed to initialize FAISS store: %s. Falling back to in-memory search.",
                    e,
                )
                self.faiss_store = None

        logger.info("RAGSystem initialized with storage: %s", self.storage_path)

    def query_knowledge_base(
        self,
        query: str,
        context: Optional[dict[str, Any]] = None,
        max_results: int = 5,
        min_confidence: float = 0.3,
    ) -> RAGResponse:
        """Query knowledge base with contextual filtering.

        :param query: Search query string
        :param context: Optional context for filtering and ranking
        :param max_results: Maximum number of source documents
        :param min_confidence: Minimum confidence threshold
        :returns: RAG response with answer and sources
        :raises RAGSystemError: If query processing fails
        """
        if not query or not query.strip():
            raise RAGSystemError("Query cannot be empty")

        try:
            logger.info("Processing RAG query: %s", query)

            # Get all active documents from knowledge base
            all_documents = list(self.knowledge_base._documents.values())
            active_documents = [doc for doc in all_documents if doc.is_active]

            if not active_documents:
                logger.warning("No active documents found in knowledge base")
                return RAGResponse(
                    answer="I don't have any information available to answer your question.",
                    sources=[],
                    confidence=0.0,
                    context_used=context or {},
                )

            # Ensure documents have embeddings
            documents_with_embeddings = []
            for doc in active_documents:
                if not doc.embedding:
                    try:
                        # Generate embedding for document
                        embedding = self.search_engine.embed_document(doc)
                        doc.set_embedding(embedding)
                        logger.debug("Generated embedding for document: %s", doc.id)
                    except Exception as exc:
                        logger.warning(
                            "Failed to generate embedding for %s: %s", doc.id, exc
                        )
                        continue

                documents_with_embeddings.append(doc)

            if not documents_with_embeddings:
                logger.warning("No documents with embeddings available")
                return RAGResponse(
                    answer="I'm unable to process your query at the moment. Please try again later.",
                    sources=[],
                    confidence=0.0,
                    context_used=context or {},
                )

            # Perform contextual search
            search_context = context.copy() if context else {}
            search_context.update(
                {"max_results": max_results, "min_confidence": min_confidence}
            )

            # Use FAISS if available for faster search
            if self.faiss_store and self.faiss_store.get_size() > 0:
                search_results = self._search_with_faiss(
                    query, documents_with_embeddings, search_context
                )
            else:
                search_results = self.search_engine.search_with_context(
                    query, documents_with_embeddings, search_context
                )

            if not search_results:
                return RAGResponse(
                    answer="I couldn't find relevant information for your query. Please try rephrasing your question or check if you're looking for information that might be in a different section.",
                    sources=[],
                    confidence=0.0,
                    context_used=context or {},
                )

            # Generate response from search results
            response = self._generate_response(query, search_results, context)

            logger.info(
                "Generated RAG response with %d sources, confidence: %.2f",
                len(response.sources),
                response.confidence,
            )

            return response

        except Exception as exc:
            logger.error("Failed to process RAG query '%s': %s", query, exc)
            raise RAGSystemError(f"Query processing failed: {exc}") from exc

    def get_contextual_examples(
        self,
        section: str,
        user_context: Optional[dict[str, Any]] = None,
        max_examples: int = 3,
    ) -> list[KnowledgeDocument]:
        """Retrieve examples relevant to specific ODCS section.

        :param section: ODCS section name (e.g., 'ingestion', 'metadata')
        :param user_context: User context for filtering
        :param max_examples: Maximum number of examples to return
        :returns: List of relevant example documents
        """
        if not section or not section.strip():
            raise RAGSystemError("Section cannot be empty")

        try:
            logger.info("Retrieving contextual examples for section: %s", section)

            # Get example documents
            example_documents = self.knowledge_base.get_documents_by_type(
                DocumentType.EXAMPLE
            )

            if not example_documents:
                logger.warning("No example documents found")
                return []

            # Filter by section relevance
            section_query = f"{section} examples configuration"
            search_context = user_context.copy() if user_context else {}
            search_context.update(
                {
                    "current_section": section,
                    "document_type": "example",
                    "max_results": max_examples,
                    "min_confidence": 0.2,  # Lower threshold for examples
                }
            )

            # Ensure documents have embeddings
            documents_with_embeddings = []
            for doc in example_documents:
                if not doc.embedding:
                    try:
                        embedding = self.search_engine.embed_document(doc)
                        doc.set_embedding(embedding)
                    except Exception as exc:
                        logger.warning(
                            "Failed to generate embedding for %s: %s", doc.id, exc
                        )
                        continue
                documents_with_embeddings.append(doc)

            if not documents_with_embeddings:
                return []

            # Search for relevant examples
            search_results = self.search_engine.search_with_context(
                section_query, documents_with_embeddings, search_context
            )

            # Extract documents from search results
            examples = [result.document for result in search_results[:max_examples]]

            logger.info(
                "Found %d contextual examples for section: %s", len(examples), section
            )
            return examples

        except Exception as exc:
            logger.error(
                "Failed to get contextual examples for section '%s': %s", section, exc
            )
            return []

    def get_validation_help(
        self,
        error_message: str,
        field_name: Optional[str] = None,
        context: Optional[dict[str, Any]] = None,
    ) -> RAGResponse:
        """Get contextual help for validation errors.

        :param error_message: Validation error message
        :param field_name: Name of the field that failed validation
        :param context: Additional context for help
        :returns: RAG response with validation help
        """
        if not error_message or not error_message.strip():
            raise RAGSystemError("Error message cannot be empty")

        try:
            logger.info("Getting validation help for error: %s", error_message)

            # Construct help query
            query_parts = ["validation error help"]
            if field_name:
                query_parts.append(field_name)
            query_parts.append(error_message)

            help_query = " ".join(query_parts)

            # Add validation-specific context
            help_context = context.copy() if context else {}
            help_context.update(
                {
                    "document_type": "best_practice",
                    "current_section": "validation",
                    "error_type": "validation",
                }
            )

            # Query for validation help
            response = self.query_knowledge_base(
                help_query, help_context, max_results=3, min_confidence=0.2
            )

            # Enhance response for validation context
            if response.sources:
                validation_answer = self._generate_validation_answer(
                    error_message, field_name, response.sources
                )
                response.answer = validation_answer

            return response

        except Exception as exc:
            logger.error("Failed to get validation help: %s", exc)
            return RAGResponse(
                answer="I'm unable to provide specific help for this validation error at the moment. Please check the ODCS documentation or try a more general query.",
                sources=[],
                confidence=0.0,
                context_used=context or {},
            )

    def add_document_to_knowledge_base(
        self, document: KnowledgeDocument, generate_embedding: bool = True
    ) -> None:
        """Add document to knowledge base with optional embedding generation.

        :param document: Document to add
        :param generate_embedding: Whether to generate embedding
        :raises RAGSystemError: If document addition fails
        """
        try:
            # Generate embedding if requested and not present
            if generate_embedding and not document.embedding:
                embedding = self.search_engine.embed_document(document)
                document.set_embedding(embedding)

            # Add to knowledge base
            self.knowledge_base.add_document(document)

            logger.info("Added document to knowledge base: %s", document.id)

        except Exception as exc:
            logger.error("Failed to add document %s: %s", document.id, exc)
            raise RAGSystemError(f"Failed to add document: {exc}") from exc

    def get_knowledge_base_statistics(self) -> dict[str, Any]:
        """Get knowledge base and search engine statistics.

        :returns: Dictionary with system statistics
        """
        try:
            kb_stats = self.knowledge_base.get_statistics()
            search_stats = self.search_engine.get_search_statistics()

            return {
                "knowledge_base": kb_stats,
                "search_engine": search_stats,
                "storage_path": str(self.storage_path),
                "model_name": self.model_name,
            }

        except Exception as exc:
            logger.error("Failed to get statistics: %s", exc)
            return {"error": str(exc), "knowledge_base": {}, "search_engine": {}}

    def _generate_response(
        self,
        query: str,
        search_results: list[DocumentSearchResult],
        context: Optional[dict[str, Any]] = None,
    ) -> RAGResponse:
        """Generate response from search results.

        :param query: Original query
        :param search_results: Search results from semantic search
        :param context: Query context
        :returns: Generated RAG response
        """
        if not search_results:
            return RAGResponse(
                answer="No relevant information found.",
                sources=[],
                confidence=0.0,
                context_used=context or {},
                source_documents=[],
            )

        # Extract source documents
        sources = [result.document for result in search_results]

        # Calculate overall confidence
        confidence = self._calculate_response_confidence(search_results)

        # Generate answer based on sources
        answer = self._synthesize_answer(query, search_results, context)

        # Extract related topics
        related_topics = self._extract_related_topics(sources)

        # Prepare source document metadata for viewer
        source_documents = []
        for doc in sources:
            source_documents.append({
                "id": doc.id,
                "title": doc.metadata.title,
                "type": doc.document_type.value if hasattr(doc.document_type, "value") else str(doc.document_type),
                "category": "/".join(doc.metadata.category_path),
                "source": doc.metadata.source or doc.id,
                "content": doc.content,
                "tags": doc.metadata.tags,
                "quality_score": doc.metadata.quality_score,
            })

        return RAGResponse(
            answer=answer,
            sources=sources,
            confidence=confidence,
            related_topics=related_topics,
            context_used=context or {},
            source_documents=source_documents,
        )

    def _calculate_response_confidence(
        self, search_results: list[DocumentSearchResult]
    ) -> float:
        """Calculate overall response confidence from search results.

        :param search_results: Search results
        :returns: Confidence score (0.0 to 1.0)
        """
        if not search_results:
            return 0.0

        # Use weighted average of relevance scores
        total_weight = 0.0
        weighted_sum = 0.0

        for i, result in enumerate(search_results):
            # Give higher weight to top results
            weight = 1.0 / (i + 1)
            weighted_sum += result.relevance_score * weight
            total_weight += weight

        confidence = weighted_sum / total_weight if total_weight > 0 else 0.0

        # Apply quality boost
        avg_quality = sum(
            doc.metadata.quality_score for doc in [r.document for r in search_results]
        ) / len(search_results)
        quality_boost = min(0.1, avg_quality / 1000)  # Small boost based on quality

        return min(1.0, confidence + quality_boost)

    def _synthesize_answer(
        self,
        query: str,
        search_results: list[DocumentSearchResult],
        context: Optional[dict[str, Any]] = None,
    ) -> str:
        """Synthesize answer from search results.

        :param query: Original query
        :param search_results: Search results
        :param context: Query context
        :returns: Synthesized answer
        """
        if not search_results:
            return "I couldn't find relevant information for your query."

        # For now, provide a structured response based on the top results
        top_result = search_results[0]
        answer_parts = []

        # Add main answer from top result
        if top_result.confidence_level == "high":
            answer_parts.append(
                f"Based on the documentation, {self._extract_key_info(top_result.document, query)}"
            )
        else:
            answer_parts.append(
                f"According to available information, {self._extract_key_info(top_result.document, query)}"
            )

        # Add supporting information from other results
        if len(search_results) > 1:
            supporting_info = []
            for result in search_results[1:3]:  # Up to 2 additional sources
                info = self._extract_key_info(result.document, query)
                if info and info not in supporting_info:
                    supporting_info.append(info)

            if supporting_info:
                answer_parts.append(f"Additionally, {' and '.join(supporting_info)}")

        # Add context-specific guidance
        if context and context.get("current_section"):
            section = context["current_section"]
            answer_parts.append(
                f"For the {section} section, refer to the provided examples and documentation."
            )

        return " ".join(answer_parts)

    def _extract_key_info(self, document: KnowledgeDocument, query: str) -> str:
        """Extract key information from document relevant to query.

        :param document: Source document
        :param query: Original query
        :returns: Key information string
        """
        # Simple extraction - could be enhanced with NLP
        content_preview = document.content[:200].replace("\n", " ").strip()
        if len(document.content) > 200:
            content_preview += "..."

        return (
            f"the {document.metadata.title} documentation explains: {content_preview}"
        )

    def _extract_related_topics(self, sources: list[KnowledgeDocument]) -> list[str]:
        """Extract related topics from source documents.

        :param sources: Source documents
        :returns: List of related topics
        """
        topics = set()

        for doc in sources:
            # Add tags as related topics
            topics.update(doc.metadata.tags)

            # Add keywords as related topics
            topics.update(doc.metadata.keywords)

            # Add category path elements
            topics.update(doc.metadata.category_path)

        # Filter and limit topics
        filtered_topics = [topic for topic in topics if len(topic) > 2]
        return sorted(filtered_topics)[:10]  # Limit to top 10

    def _generate_validation_answer(
        self,
        error_message: str,
        field_name: Optional[str],
        sources: list[KnowledgeDocument],
    ) -> str:
        """Generate validation-specific answer.

        :param error_message: Validation error message
        :param field_name: Field that failed validation
        :param sources: Source documents
        :returns: Validation help answer
        """
        answer_parts = []

        if field_name:
            answer_parts.append(f"For the '{field_name}' field validation error:")

        answer_parts.append(f"The error '{error_message}' typically occurs when:")

        # Extract validation guidance from sources
        for doc in sources[:2]:  # Use top 2 sources
            content_snippet = doc.content[:150].replace("\n", " ").strip()
            answer_parts.append(f"- {content_snippet}")

        answer_parts.append(
            "Please check the field value against the ODCS specification requirements."
        )

        return " ".join(answer_parts)

    def _search_with_faiss(
        self, query: str, documents: list[KnowledgeDocument], context: dict[str, Any]
    ) -> list:
        """Search using FAISS for faster retrieval.

        :param query: Search query
        :param documents: Available documents
        :param context: Search context
        :returns: Search results
        """
        try:
            # Generate query embedding
            query_embedding = self.search_engine.embed_query(query)

            # Search FAISS index
            max_results = context.get("max_results", 10)
            min_confidence = context.get("min_confidence", 0.3)

            faiss_results = self.faiss_store.search(
                query_embedding,
                k=max_results * 2,  # Get more results for filtering
                min_score=min_confidence,
            )

            # Map FAISS results to documents
            doc_map = {doc.id: doc for doc in documents}
            search_results = []

            for doc_id, score in faiss_results:
                if doc_id in doc_map:
                    doc = doc_map[doc_id]
                    from .models import DocumentSearchResult

                    confidence_level = (
                        "high" if score >= 0.8 else "medium" if score >= 0.6 else "low"
                    )

                    result = DocumentSearchResult(
                        document=doc,
                        relevance_score=score,
                        confidence_level=confidence_level,
                        matched_sections=[],
                        highlighted_content=None,
                    )
                    search_results.append(result)

            # Apply contextual ranking
            search_results = self.search_engine._apply_contextual_ranking(
                search_results, context
            )

            return search_results[:max_results]

        except Exception as e:
            logger.error("FAISS search failed: %s. Falling back to standard search.", e)
            # Fallback to standard search
            return self.search_engine.search_with_context(query, documents, context)
