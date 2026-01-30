"""
Conversation context management for ODCS Agent.

This module implements hierarchical context management with intelligent
compression, persistence, and restoration capabilities.
"""

import json
import logging
import re
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any

from backend.models import ExperienceLevel, ODCSSection

logger = logging.getLogger(__name__)


class ContextLayer(str, Enum):
    """Context layer types for hierarchical management."""

    SESSION = "session"
    DATACONTRACT = "datacontract"
    CONVERSATION = "conversation"


class MessageImportance(str, Enum):
    """Message importance levels for compression prioritization."""

    CRITICAL = "critical"  # Must preserve (errors, decisions, key facts)
    HIGH = "high"  # Important context (validations, suggestions)
    MEDIUM = "medium"  # Useful context (questions, explanations)
    LOW = "low"  # Can be summarized (greetings, acknowledgments)


@dataclass
class SessionContext:
    """Session-level context (user preferences, experience level)."""

    session_id: str
    user_id: str | None = None
    experience_level: ExperienceLevel = ExperienceLevel.INTERMEDIATE
    language: str = "en"
    preferences: dict[str, Any] = field(default_factory=dict)
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    last_active: str = field(default_factory=lambda: datetime.now().isoformat())

    def to_dict(self) -> dict[str, Any]:
        """Convert to dictionary for serialization."""
        return {
            "session_id": self.session_id,
            "user_id": self.user_id,
            "experience_level": self.experience_level.value,
            "language": self.language,
            "preferences": self.preferences,
            "created_at": self.created_at,
            "last_active": self.last_active,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "SessionContext":
        """Create from dictionary."""
        return cls(
            session_id=data["session_id"],
            user_id=data.get("user_id"),
            experience_level=ExperienceLevel(
                data.get("experience_level", "intermediate")
            ),
            language=data.get("language", "en"),
            preferences=data.get("preferences", {}),
            created_at=data.get("created_at", datetime.now().isoformat()),
            last_active=data.get("last_active", datetime.now().isoformat()),
        )


@dataclass
class DataContractContext:
    """DataContract-level context (current contract state, sections)."""

    contract_id: str | None = None
    current_section: ODCSSection | None = None
    completed_sections: list[str] = field(default_factory=list)
    contract_data: dict[str, Any] = field(default_factory=dict)
    validation_history: list[dict[str, Any]] = field(default_factory=list)
    last_modified: str = field(default_factory=lambda: datetime.now().isoformat())

    def to_dict(self) -> dict[str, Any]:
        """Convert to dictionary for serialization."""
        return {
            "contract_id": self.contract_id,
            "current_section": (
                self.current_section.value if self.current_section else None
            ),
            "completed_sections": self.completed_sections,
            "contract_data": self.contract_data,
            "validation_history": self.validation_history,
            "last_modified": self.last_modified,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "DataContractContext":
        """Create from dictionary."""
        current_section = data.get("current_section")
        return cls(
            contract_id=data.get("contract_id"),
            current_section=(ODCSSection(current_section) if current_section else None),
            completed_sections=data.get("completed_sections", []),
            contract_data=data.get("contract_data", {}),
            validation_history=data.get("validation_history", []),
            last_modified=data.get("last_modified", datetime.now().isoformat()),
        )


@dataclass
class ConversationMessage:
    """Single conversation message with metadata."""

    role: str  # "user" or "assistant"
    content: str
    timestamp: str
    intent: str | None = None
    context: dict[str, Any] = field(default_factory=dict)
    suggestions: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)
    importance: MessageImportance = MessageImportance.MEDIUM

    def to_dict(self) -> dict[str, Any]:
        """Convert to dictionary for serialization."""
        return {
            "role": self.role,
            "content": self.content,
            "timestamp": self.timestamp,
            "intent": self.intent,
            "context": self.context,
            "suggestions": self.suggestions,
            "metadata": self.metadata,
            "importance": self.importance.value,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "ConversationMessage":
        """Create from dictionary."""
        return cls(
            role=data["role"],
            content=data["content"],
            timestamp=data["timestamp"],
            intent=data.get("intent"),
            context=data.get("context", {}),
            suggestions=data.get("suggestions", []),
            metadata=data.get("metadata", {}),
            importance=MessageImportance(data.get("importance", "medium")),
        )

    def get_size(self) -> int:
        """Estimate message size in characters."""
        return len(self.content) + len(json.dumps(self.context))

    def calculate_importance(self) -> MessageImportance:
        """
        Calculate message importance based on content and metadata.

        :returns: Importance level for compression prioritization
        """
        # Critical: Errors, decisions, key configuration changes
        if self.metadata.get("validation_error"):
            return MessageImportance.CRITICAL
        if self.metadata.get("decision"):
            return MessageImportance.CRITICAL
        if self.metadata.get("configuration_change"):
            return MessageImportance.CRITICAL

        # High: Validations, suggestions, section completions
        if self.intent in [
            "validation_request",
            "section_complete",
            "review_request",
        ]:
            return MessageImportance.HIGH
        if self.suggestions:
            return MessageImportance.HIGH

        # Low: Greetings, acknowledgments, simple confirmations
        content_lower = self.content.lower()
        if any(
            greeting in content_lower
            for greeting in ["hello", "hi", "thanks", "thank you", "ok", "okay"]
        ):
            if len(self.content) < 50:  # Short greetings
                return MessageImportance.LOW

        # Medium: Everything else
        return MessageImportance.MEDIUM


@dataclass
class ConversationContext:
    """Conversation-level context (message history, topics)."""

    messages: list[ConversationMessage] = field(default_factory=list)
    recent_topics: list[str] = field(default_factory=list)
    conversation_summary: str | None = None
    total_interactions: int = 0

    def add_message(self, message: ConversationMessage) -> None:
        """Add message to conversation history."""
        self.messages.append(message)
        self.total_interactions += 1

    def get_recent_messages(self, count: int = 5) -> list[ConversationMessage]:
        """Get most recent messages."""
        return self.messages[-count:] if self.messages else []

    def get_size(self) -> int:
        """Calculate total context size in characters."""
        return sum(msg.get_size() for msg in self.messages) + len(
            self.conversation_summary or ""
        )

    def to_dict(self) -> dict[str, Any]:
        """Convert to dictionary for serialization."""
        return {
            "messages": [msg.to_dict() for msg in self.messages],
            "recent_topics": self.recent_topics,
            "conversation_summary": self.conversation_summary,
            "total_interactions": self.total_interactions,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "ConversationContext":
        """Create from dictionary."""
        return cls(
            messages=[
                ConversationMessage.from_dict(msg) for msg in data.get("messages", [])
            ],
            recent_topics=data.get("recent_topics", []),
            conversation_summary=data.get("conversation_summary"),
            total_interactions=data.get("total_interactions", 0),
        )


class ConversationContextManager:
    """
    Manages conversation context with hierarchical layers and compression.

    Implements intelligent context management with:
    - Hierarchical context layers (session, datacontract, conversation)
    - Context size monitoring and automatic compression
    - Context persistence and restoration
    - Essential information preservation
    """

    def __init__(
        self,
        max_context_size: int = 10000,
        compression_threshold: float = 0.8,
        storage_manager: Any | None = None,
        min_messages_to_keep: int = 5,
        enable_semantic_compression: bool = True,
    ):
        """
        Initialize context manager.

        :param max_context_size: Maximum context size in characters
        :param compression_threshold: Trigger compression at this % of max
        :param storage_manager: Storage manager for persistence
        :param min_messages_to_keep: Minimum recent messages to preserve
        :param enable_semantic_compression: Use semantic importance scoring
        """
        self.max_context_size = max_context_size
        self.compression_threshold = compression_threshold
        self.storage_manager = storage_manager
        self.min_messages_to_keep = min_messages_to_keep
        self.enable_semantic_compression = enable_semantic_compression

        # Initialize context layers
        self.session_context: SessionContext | None = None
        self.datacontract_context = DataContractContext()
        self.conversation_context = ConversationContext()

        logger.info(
            "ConversationContextManager initialized with max_size=%d, "
            "semantic_compression=%s",
            max_context_size,
            enable_semantic_compression,
        )

    def initialize_session(
        self,
        session_id: str,
        user_id: str | None = None,
        experience_level: ExperienceLevel = ExperienceLevel.INTERMEDIATE,
        language: str = "en",
    ) -> None:
        """
        Initialize a new session context.

        :param session_id: Unique session identifier
        :param user_id: Optional user identifier
        :param experience_level: User's experience level
        :param language: User's preferred language
        """
        self.session_context = SessionContext(
            session_id=session_id,
            user_id=user_id,
            experience_level=experience_level,
            language=language,
        )
        logger.info("Session initialized: %s", session_id)

    def update_session_preferences(self, preferences: dict[str, Any]) -> None:
        """Update session preferences."""
        if self.session_context:
            self.session_context.preferences.update(preferences)
            self.session_context.last_active = datetime.now().isoformat()

    def update_datacontract_context(
        self,
        contract_id: str | None = None,
        current_section: ODCSSection | None = None,
        contract_data: dict[str, Any] | None = None,
    ) -> None:
        """
        Update DataContract context.

        :param contract_id: Contract identifier
        :param current_section: Current section being edited
        :param contract_data: Contract data to merge
        """
        if contract_id is not None:
            self.datacontract_context.contract_id = contract_id

        if current_section is not None:
            self.datacontract_context.current_section = current_section

        if contract_data is not None:
            self.datacontract_context.contract_data.update(contract_data)
            self.datacontract_context.last_modified = datetime.now().isoformat()

        logger.debug(
            "DataContract context updated: contract_id=%s, section=%s",
            contract_id,
            current_section,
        )

    def add_user_message(
        self,
        content: str,
        intent: str | None = None,
        context: dict[str, Any] | None = None,
        importance: MessageImportance | None = None,
    ) -> None:
        """
        Add user message to conversation history.

        :param content: Message content
        :param intent: Detected user intent
        :param context: Additional context metadata
        :param importance: Override automatic importance calculation
        """
        message = ConversationMessage(
            role="user",
            content=content,
            timestamp=datetime.now().isoformat(),
            intent=intent,
            context=context or {},
        )

        # Calculate importance if not provided
        if importance is None and self.enable_semantic_compression:
            message.importance = message.calculate_importance()
        elif importance is not None:
            message.importance = importance

        self.conversation_context.add_message(message)

        # Check if compression needed
        self._check_and_compress()

    def add_assistant_message(
        self,
        content: str,
        suggestions: list[str] | None = None,
        metadata: dict[str, Any] | None = None,
        importance: MessageImportance | None = None,
    ) -> None:
        """
        Add assistant message to conversation history.

        :param content: Message content
        :param suggestions: Suggestions provided
        :param metadata: Additional metadata
        :param importance: Override automatic importance calculation
        """
        message = ConversationMessage(
            role="assistant",
            content=content,
            timestamp=datetime.now().isoformat(),
            suggestions=suggestions or [],
            metadata=metadata or {},
        )

        # Calculate importance if not provided
        if importance is None and self.enable_semantic_compression:
            message.importance = message.calculate_importance()
        elif importance is not None:
            message.importance = importance

        self.conversation_context.add_message(message)

        # Check if compression needed
        self._check_and_compress()

    def get_context_size(self) -> int:
        """Calculate total context size across all layers."""
        size = 0

        # Session context size
        if self.session_context:
            size += len(json.dumps(self.session_context.to_dict()))

        # DataContract context size
        size += len(json.dumps(self.datacontract_context.to_dict()))

        # Conversation context size
        size += self.conversation_context.get_size()

        return size

    def _check_and_compress(self) -> None:
        """Check context size and compress if needed."""
        current_size = self.get_context_size()
        threshold_size = int(self.max_context_size * self.compression_threshold)

        if current_size > threshold_size:
            logger.info(
                "Context size %d exceeds threshold %d, compressing...",
                current_size,
                threshold_size,
            )
            self.compress_context()

    def compress_context(self) -> None:
        """
        Compress conversation context using intelligent strategies.

        Advanced compression strategies:
        1. Semantic importance scoring - Preserve critical messages
        2. Topic clustering - Group related messages
        3. Recency weighting - Keep recent messages
        4. Essential context preservation - Never lose key information
        """
        messages = self.conversation_context.messages

        if len(messages) <= self.min_messages_to_keep:
            # Not enough messages to compress
            logger.debug("Skipping compression: only %d messages", len(messages))
            return

        # Calculate importance scores for all messages
        if self.enable_semantic_compression:
            self._update_message_importance(messages)

        # Separate messages by importance
        critical_messages = [
            msg for msg in messages if msg.importance == MessageImportance.CRITICAL
        ]
        recent_messages = messages[-self.min_messages_to_keep :]

        # Combine critical and recent (deduplicate)
        preserved_message_ids = {id(msg) for msg in recent_messages}
        for msg in critical_messages:
            if id(msg) not in preserved_message_ids:
                preserved_message_ids.add(id(msg))

        # Get messages to compress (not preserved)
        messages_to_compress = [
            msg for msg in messages if id(msg) not in preserved_message_ids
        ]

        # Generate intelligent summary
        if messages_to_compress:
            summary = self._generate_intelligent_summary(messages_to_compress)
        else:
            summary = self.conversation_context.conversation_summary or ""

        # Keep preserved messages in chronological order
        preserved_messages = [
            msg for msg in messages if id(msg) in preserved_message_ids
        ]

        # Update conversation context
        self.conversation_context.messages = preserved_messages
        self.conversation_context.conversation_summary = summary

        logger.info(
            "Context compressed: %d messages summarized, %d preserved "
            "(%d critical, %d recent)",
            len(messages_to_compress),
            len(preserved_messages),
            len(critical_messages),
            len(recent_messages),
        )

    def _update_message_importance(self, messages: list[ConversationMessage]) -> None:
        """
        Update importance scores for messages.

        :param messages: Messages to score
        """
        for msg in messages:
            msg.importance = msg.calculate_importance()

    def _generate_intelligent_summary(self, messages: list[ConversationMessage]) -> str:
        """
        Generate intelligent summary using multiple strategies.

        Strategies:
        1. Topic extraction - Identify main topics discussed
        2. Decision tracking - Capture key decisions made
        3. Error tracking - Record validation errors
        4. Progress tracking - Note sections completed
        5. Temporal clustering - Group by time periods

        :param messages: Messages to summarize
        :returns: Comprehensive summary text
        """
        if not messages:
            return self.conversation_context.conversation_summary or ""

        # Extract structured information
        topics = self._extract_topics(messages)
        decisions = self._extract_decisions(messages)
        errors = self._extract_errors(messages)
        sections_discussed = self._extract_sections(messages)
        key_facts = self._extract_key_facts(messages)

        # Build structured summary
        summary_parts = []

        # Add existing summary if present
        if self.conversation_context.conversation_summary:
            summary_parts.append(
                f"Previous: {self.conversation_context.conversation_summary}"
            )

        # Topics discussed
        if topics:
            topic_summary = self._format_topics(topics)
            summary_parts.append(f"Topics: {topic_summary}")

        # Sections worked on
        if sections_discussed:
            sections_str = ", ".join(sorted(sections_discussed))
            summary_parts.append(f"Sections: {sections_str}")

        # Key decisions
        if decisions:
            decisions_str = "; ".join(decisions[:5])  # Top 5 decisions
            summary_parts.append(f"Decisions: {decisions_str}")

        # Errors encountered
        if errors:
            errors_str = "; ".join(errors[:3])  # Top 3 errors
            summary_parts.append(f"Issues: {errors_str}")

        # Key facts
        if key_facts:
            facts_str = "; ".join(key_facts[:3])  # Top 3 facts
            summary_parts.append(f"Key facts: {facts_str}")

        # Interaction count
        summary_parts.append(f"Interactions: {len(messages)}")

        return " | ".join(summary_parts)

    def _extract_topics(self, messages: list[ConversationMessage]) -> Counter:
        """
        Extract topics from messages using intent and content analysis.

        :param messages: Messages to analyze
        :returns: Counter of topics with frequencies
        """
        topics = Counter()

        for msg in messages:
            # Extract from intent
            if msg.intent:
                topics[msg.intent] += 1

            # Extract from context
            if msg.context.get("section"):
                topics[f"section_{msg.context['section']}"] += 1

            # Extract from content (simple keyword matching)
            content_lower = msg.content.lower()
            keywords = [
                "validation",
                "error",
                "suggestion",
                "example",
                "help",
                "review",
                "complete",
            ]
            for keyword in keywords:
                if keyword in content_lower:
                    topics[keyword] += 1

        return topics

    def _extract_decisions(self, messages: list[ConversationMessage]) -> list[str]:
        """
        Extract key decisions from messages.

        :param messages: Messages to analyze
        :returns: List of decision descriptions
        """
        decisions = []

        for msg in messages:
            # From metadata
            if msg.metadata.get("decision"):
                decisions.append(msg.metadata["decision"])

            # From configuration changes
            if msg.metadata.get("configuration_change"):
                change = msg.metadata["configuration_change"]
                decisions.append(f"Set {change.get('field')} to {change.get('value')}")

            # Pattern matching in content
            if msg.role == "user":
                content = msg.content.lower()
                # Look for decision patterns
                if any(
                    phrase in content
                    for phrase in [
                        "i want to use",
                        "i'll use",
                        "let's use",
                        "set it to",
                    ]
                ):
                    # Extract the decision (simplified)
                    decisions.append(msg.content[:100])

        return decisions

    def _extract_errors(self, messages: list[ConversationMessage]) -> list[str]:
        """
        Extract validation errors and issues.

        :param messages: Messages to analyze
        :returns: List of error descriptions
        """
        errors = []

        for msg in messages:
            # From metadata
            if msg.metadata.get("validation_error"):
                errors.append(msg.metadata["validation_error"])

            # From content patterns
            if "error" in msg.content.lower() or "invalid" in msg.content.lower():
                # Extract error description (first sentence)
                sentences = msg.content.split(".")
                if sentences:
                    errors.append(sentences[0][:100])

        return errors

    def _extract_sections(self, messages: list[ConversationMessage]) -> set[str]:
        """
        Extract ODCS sections discussed.

        :param messages: Messages to analyze
        :returns: Set of section names
        """
        sections = set()

        for msg in messages:
            # From context
            if msg.context.get("section"):
                sections.add(msg.context["section"])

            # From intent
            if msg.intent and "section" in msg.intent:
                sections.add(msg.intent.replace("section_", ""))

            # Pattern matching
            content_lower = msg.content.lower()
            for section in [
                "metadata",
                "scheduling",
                "technical_ingestion",
                "functional_ingestion",
                "data_quality",
            ]:
                if section in content_lower:
                    sections.add(section)

        return sections

    def _extract_key_facts(self, messages: list[ConversationMessage]) -> list[str]:
        """
        Extract key facts and important information.

        :param messages: Messages to analyze
        :returns: List of key facts
        """
        facts = []

        for msg in messages:
            # From metadata
            if msg.metadata.get("key_fact"):
                facts.append(msg.metadata["key_fact"])

            # From suggestions (important recommendations)
            if msg.suggestions and msg.importance == MessageImportance.HIGH:
                facts.append(f"Suggested: {msg.suggestions[0]}")

        return facts

    def _format_topics(self, topics: Counter) -> str:
        """
        Format topics counter into readable string.

        :param topics: Counter of topics
        :returns: Formatted topic string
        """
        # Get top 5 topics
        top_topics = topics.most_common(5)

        # Format as "topic1(3), topic2(2), ..."
        formatted = ", ".join(f"{topic}({count})" for topic, count in top_topics)

        return formatted

    def get_compression_stats(self) -> dict[str, Any]:
        """
        Get statistics about context compression.

        :returns: Dictionary with compression metrics
        """
        messages = self.conversation_context.messages

        if not messages:
            return {
                "total_messages": 0,
                "by_importance": {},
                "compression_ratio": 0.0,
                "summary_length": 0,
            }

        # Count by importance
        importance_counts = defaultdict(int)
        for msg in messages:
            importance_counts[msg.importance.value] += 1

        # Calculate compression ratio
        summary_length = len(self.conversation_context.conversation_summary or "")
        total_size = self.conversation_context.get_size()
        compression_ratio = summary_length / total_size if total_size > 0 else 0.0

        return {
            "total_messages": len(messages),
            "by_importance": dict(importance_counts),
            "compression_ratio": compression_ratio,
            "summary_length": summary_length,
            "has_summary": bool(self.conversation_context.conversation_summary),
        }

    def force_aggressive_compression(self, target_message_count: int = 3) -> None:
        """
        Force aggressive compression to reduce context size dramatically.

        Use when context size is critically high and normal compression
        isn't sufficient.

        :param target_message_count: Target number of messages to keep
        """
        messages = self.conversation_context.messages

        if len(messages) <= target_message_count:
            logger.debug("No aggressive compression needed")
            return

        # Update importance scores
        if self.enable_semantic_compression:
            self._update_message_importance(messages)

        # Keep only critical messages and most recent
        critical_messages = [
            msg for msg in messages if msg.importance == MessageImportance.CRITICAL
        ]

        # If we have too many critical messages, keep most recent critical
        if len(critical_messages) > target_message_count:
            critical_messages = critical_messages[-target_message_count:]

        # Fill remaining slots with most recent messages
        remaining_slots = target_message_count - len(critical_messages)
        recent_messages = []
        if remaining_slots > 0:
            # Get recent messages that aren't already in critical
            critical_ids = {id(msg) for msg in critical_messages}
            recent_messages = [
                msg
                for msg in messages[-remaining_slots:]
                if id(msg) not in critical_ids
            ]

        # Combine and sort chronologically
        preserved_messages = sorted(
            critical_messages + recent_messages,
            key=lambda m: m.timestamp,
        )

        # Summarize everything else
        messages_to_compress = [
            msg
            for msg in messages
            if id(msg) not in {id(m) for m in preserved_messages}
        ]

        summary = self._generate_intelligent_summary(messages_to_compress)

        # Update context
        self.conversation_context.messages = preserved_messages
        self.conversation_context.conversation_summary = summary

        logger.warning(
            "Aggressive compression: %d messages compressed to %d " "(target: %d)",
            len(messages),
            len(preserved_messages),
            target_message_count,
        )

    def get_context_for_agent(self) -> dict[str, Any]:
        """
        Get context formatted for agent consumption.

        :returns: Context dictionary with all relevant information
        """
        context = {}

        # Session context
        if self.session_context:
            context["session"] = {
                "session_id": self.session_context.session_id,
                "experience_level": self.session_context.experience_level.value,
                "language": self.session_context.language,
                "preferences": self.session_context.preferences,
            }

        # DataContract context
        context["datacontract"] = {
            "contract_id": self.datacontract_context.contract_id,
            "current_section": (
                self.datacontract_context.current_section.value
                if self.datacontract_context.current_section
                else None
            ),
            "completed_sections": self.datacontract_context.completed_sections,
            "contract_data": self.datacontract_context.contract_data,
        }

        # Conversation context
        recent_messages = self.conversation_context.get_recent_messages(5)
        context["conversation"] = {
            "recent_messages": [msg.to_dict() for msg in recent_messages],
            "recent_topics": self.conversation_context.recent_topics,
            "summary": self.conversation_context.conversation_summary,
            "total_interactions": self.conversation_context.total_interactions,
        }

        return context

    def save_context(self, path: str | None = None) -> None:
        """
        Persist context to storage.

        :param path: Optional custom storage path
        """
        if not self.storage_manager:
            logger.warning("No storage manager configured, skipping save")
            return

        try:
            context_data = {
                "session": (
                    self.session_context.to_dict() if self.session_context else None
                ),
                "datacontract": self.datacontract_context.to_dict(),
                "conversation": self.conversation_context.to_dict(),
                "saved_at": datetime.now().isoformat(),
            }

            # Determine storage path
            if path is None and self.session_context:
                path = f"contexts/{self.session_context.session_id}.json"

            if path:
                # Use storage manager to save
                self.storage_manager.file_storage.write_file(
                    path, json.dumps(context_data, indent=2)
                )
                logger.info("Context saved to: %s", path)
            else:
                logger.warning("No path available for context save")

        except Exception as e:
            logger.error("Failed to save context: %s", e)

    def restore_context(self, path: str | None = None) -> bool:
        """
        Restore context from storage.

        :param path: Optional custom storage path
        :returns: True if restoration successful
        """
        if not self.storage_manager:
            logger.warning("No storage manager configured, skipping restore")
            return False

        try:
            # Determine storage path
            if path is None and self.session_context:
                path = f"contexts/{self.session_context.session_id}.json"

            if not path:
                logger.warning("No path available for context restore")
                return False

            # Load from storage
            content = self.storage_manager.file_storage.read_file(path)
            context_data = json.loads(content)

            # Restore contexts
            if context_data.get("session"):
                self.session_context = SessionContext.from_dict(context_data["session"])

            if context_data.get("datacontract"):
                self.datacontract_context = DataContractContext.from_dict(
                    context_data["datacontract"]
                )

            if context_data.get("conversation"):
                self.conversation_context = ConversationContext.from_dict(
                    context_data["conversation"]
                )

            logger.info("Context restored from: %s", path)
            return True

        except FileNotFoundError:
            logger.info("No saved context found at: %s", path)
            return False
        except Exception as e:
            logger.error("Failed to restore context: %s", e)
            return False

    def clear_conversation_history(self) -> None:
        """Clear conversation history while preserving session and contract context."""
        self.conversation_context = ConversationContext()
        logger.info("Conversation history cleared")

    def reset_context(self) -> None:
        """Reset all context layers."""
        self.session_context = None
        self.datacontract_context = DataContractContext()
        self.conversation_context = ConversationContext()
        logger.info("All context layers reset")

    def get_context_summary(self) -> dict[str, Any]:
        """
        Get a summary of current context state.

        :returns: Summary dictionary with key metrics
        """
        return {
            "session_active": self.session_context is not None,
            "session_id": (
                self.session_context.session_id if self.session_context else None
            ),
            "contract_id": self.datacontract_context.contract_id,
            "current_section": (
                self.datacontract_context.current_section.value
                if self.datacontract_context.current_section
                else None
            ),
            "message_count": len(self.conversation_context.messages),
            "total_interactions": self.conversation_context.total_interactions,
            "context_size": self.get_context_size(),
            "max_size": self.max_context_size,
            "compression_needed": (
                self.get_context_size()
                > self.max_context_size * self.compression_threshold
            ),
        }
