"""
Unit tests for ConversationContextManager.

Tests context initialization, updates, compression, and persistence.
"""

import json
from datetime import datetime
from unittest.mock import Mock

import pytest

from backend.agent.context_manager import (
    ConversationContext,
    ConversationContextManager,
    ConversationMessage,
    DataContractContext,
    MessageImportance,
    SessionContext,
)
from backend.models import ExperienceLevel, ODCSSection


class TestSessionContext:
    """Test SessionContext data class."""

    def test_session_context_creation(self):
        """Test creating a session context."""
        session = SessionContext(
            session_id="test-session-123",
            user_id="user-456",
            experience_level=ExperienceLevel.BEGINNER,
            language="es",
        )

        assert session.session_id == "test-session-123"
        assert session.user_id == "user-456"
        assert session.experience_level == ExperienceLevel.BEGINNER
        assert session.language == "es"
        assert isinstance(session.preferences, dict)

    def test_session_context_to_dict(self):
        """Test serialization to dictionary."""
        session = SessionContext(
            session_id="test-session",
            experience_level=ExperienceLevel.ADVANCED,
        )

        data = session.to_dict()

        assert data["session_id"] == "test-session"
        assert data["experience_level"] == "advanced"
        assert "created_at" in data
        assert "last_active" in data

    def test_session_context_from_dict(self):
        """Test deserialization from dictionary."""
        data = {
            "session_id": "restored-session",
            "user_id": "user-789",
            "experience_level": "intermediate",
            "language": "fr",
            "preferences": {"theme": "dark"},
            "created_at": "2024-01-01T00:00:00",
            "last_active": "2024-01-01T12:00:00",
        }

        session = SessionContext.from_dict(data)

        assert session.session_id == "restored-session"
        assert session.user_id == "user-789"
        assert session.experience_level == ExperienceLevel.INTERMEDIATE
        assert session.language == "fr"
        assert session.preferences == {"theme": "dark"}


class TestDataContractContext:
    """Test DataContractContext data class."""

    def test_datacontract_context_creation(self):
        """Test creating a DataContract context."""
        context = DataContractContext(
            contract_id="contract-123",
            current_section=ODCSSection.METADATA,
            completed_sections=["metadata"],
        )

        assert context.contract_id == "contract-123"
        assert context.current_section == ODCSSection.METADATA
        assert "metadata" in context.completed_sections

    def test_datacontract_context_to_dict(self):
        """Test serialization to dictionary."""
        context = DataContractContext(
            contract_id="contract-456",
            current_section=ODCSSection.SCHEDULING,
            contract_data={"metadata": {"id": "test"}},
        )

        data = context.to_dict()

        assert data["contract_id"] == "contract-456"
        assert data["current_section"] == "scheduling"
        assert data["contract_data"]["metadata"]["id"] == "test"

    def test_datacontract_context_from_dict(self):
        """Test deserialization from dictionary."""
        data = {
            "contract_id": "restored-contract",
            "current_section": "technical_ingestion",
            "completed_sections": ["metadata", "scheduling"],
            "contract_data": {"metadata": {"version": "1.0.0"}},
            "validation_history": [],
            "last_modified": "2024-01-01T00:00:00",
        }

        context = DataContractContext.from_dict(data)

        assert context.contract_id == "restored-contract"
        assert context.current_section == ODCSSection.TECHNICAL_INGESTION
        assert len(context.completed_sections) == 2


class TestConversationMessage:
    """Test ConversationMessage data class."""

    def test_message_creation(self):
        """Test creating a conversation message."""
        msg = ConversationMessage(
            role="user",
            content="What is Contract ID?",
            timestamp=datetime.now().isoformat(),
            intent="field_help",
        )

        assert msg.role == "user"
        assert msg.content == "What is Contract ID?"
        assert msg.intent == "field_help"

    def test_message_size_calculation(self):
        """Test message size estimation."""
        msg = ConversationMessage(
            role="assistant",
            content="Contract ID is a unique identifier.",
            timestamp=datetime.now().isoformat(),
            context={"section": "metadata"},
        )

        size = msg.get_size()
        assert size > 0
        assert size > len(msg.content)  # Includes context

    def test_message_serialization(self):
        """Test message to/from dict."""
        msg = ConversationMessage(
            role="user",
            content="Test message",
            timestamp="2024-01-01T00:00:00",
            suggestions=["suggestion1", "suggestion2"],
        )

        data = msg.to_dict()
        restored = ConversationMessage.from_dict(data)

        assert restored.role == msg.role
        assert restored.content == msg.content
        assert restored.suggestions == msg.suggestions


class TestConversationContext:
    """Test ConversationContext data class."""

    def test_add_message(self):
        """Test adding messages to conversation."""
        context = ConversationContext()

        msg1 = ConversationMessage(
            role="user",
            content="Hello",
            timestamp=datetime.now().isoformat(),
        )
        msg2 = ConversationMessage(
            role="assistant",
            content="Hi there!",
            timestamp=datetime.now().isoformat(),
        )

        context.add_message(msg1)
        context.add_message(msg2)

        assert len(context.messages) == 2
        assert context.total_interactions == 2

    def test_get_recent_messages(self):
        """Test retrieving recent messages."""
        context = ConversationContext()

        # Add 10 messages
        for i in range(10):
            msg = ConversationMessage(
                role="user" if i % 2 == 0 else "assistant",
                content=f"Message {i}",
                timestamp=datetime.now().isoformat(),
            )
            context.add_message(msg)

        recent = context.get_recent_messages(5)

        assert len(recent) == 5
        assert recent[-1].content == "Message 9"

    def test_context_size_calculation(self):
        """Test conversation context size calculation."""
        context = ConversationContext()

        msg = ConversationMessage(
            role="user",
            content="Test message",
            timestamp=datetime.now().isoformat(),
        )
        context.add_message(msg)

        size = context.get_size()
        assert size > 0


class TestConversationContextManager:
    """Test ConversationContextManager class."""

    def test_initialization(self):
        """Test context manager initialization."""
        manager = ConversationContextManager(
            max_context_size=5000, compression_threshold=0.75
        )

        assert manager.max_context_size == 5000
        assert manager.compression_threshold == 0.75
        assert manager.session_context is None
        assert isinstance(manager.datacontract_context, DataContractContext)
        assert isinstance(manager.conversation_context, ConversationContext)

    def test_initialize_session(self):
        """Test session initialization."""
        manager = ConversationContextManager()

        manager.initialize_session(
            session_id="test-session",
            user_id="user-123",
            experience_level=ExperienceLevel.ADVANCED,
            language="en",
        )

        assert manager.session_context is not None
        assert manager.session_context.session_id == "test-session"
        assert manager.session_context.user_id == "user-123"
        assert manager.session_context.experience_level == ExperienceLevel.ADVANCED

    def test_update_session_preferences(self):
        """Test updating session preferences."""
        manager = ConversationContextManager()
        manager.initialize_session("test-session")

        manager.update_session_preferences({"theme": "dark", "notifications": True})

        assert manager.session_context.preferences["theme"] == "dark"
        assert manager.session_context.preferences["notifications"] is True

    def test_update_datacontract_context(self):
        """Test updating DataContract context."""
        manager = ConversationContextManager()

        manager.update_datacontract_context(
            contract_id="contract-123",
            current_section=ODCSSection.METADATA,
            contract_data={"metadata": {"id": "test"}},
        )

        assert manager.datacontract_context.contract_id == "contract-123"
        assert manager.datacontract_context.current_section == ODCSSection.METADATA
        assert "metadata" in manager.datacontract_context.contract_data

    def test_add_user_message(self):
        """Test adding user message."""
        manager = ConversationContextManager()

        manager.add_user_message(
            content="What is Contract ID?",
            intent="field_help",
            context={"section": "metadata"},
        )

        messages = manager.conversation_context.messages
        assert len(messages) == 1
        assert messages[0].role == "user"
        assert messages[0].intent == "field_help"

    def test_add_assistant_message(self):
        """Test adding assistant message."""
        manager = ConversationContextManager()

        manager.add_assistant_message(
            content="Contract ID is a unique identifier.",
            suggestions=["Use lowercase", "Include version"],
            metadata={"helpful": True},
        )

        messages = manager.conversation_context.messages
        assert len(messages) == 1
        assert messages[0].role == "assistant"
        assert len(messages[0].suggestions) == 2

    def test_get_context_size(self):
        """Test context size calculation."""
        manager = ConversationContextManager()
        manager.initialize_session("test-session")

        # Add some messages
        for i in range(5):
            manager.add_user_message(f"Message {i}")
            manager.add_assistant_message(f"Response {i}")

        size = manager.get_context_size()
        assert size > 0

    def test_compress_context(self):
        """Test context compression."""
        manager = ConversationContextManager(max_context_size=1000)

        # Add many messages to trigger compression
        for i in range(20):
            manager.add_user_message(f"User message {i}" * 10)
            manager.add_assistant_message(f"Assistant response {i}" * 10)

        # Manually trigger compression
        manager.compress_context()

        # Should keep only recent messages
        assert len(manager.conversation_context.messages) <= 5
        # Should have a summary
        assert manager.conversation_context.conversation_summary is not None

    def test_get_context_for_agent(self):
        """Test getting context formatted for agent."""
        manager = ConversationContextManager()
        manager.initialize_session(
            "test-session", experience_level=ExperienceLevel.BEGINNER
        )
        manager.update_datacontract_context(
            contract_id="contract-123", current_section=ODCSSection.METADATA
        )
        manager.add_user_message("Hello")

        context = manager.get_context_for_agent()

        assert "session" in context
        assert context["session"]["session_id"] == "test-session"
        assert "datacontract" in context
        assert context["datacontract"]["contract_id"] == "contract-123"
        assert "conversation" in context
        assert len(context["conversation"]["recent_messages"]) == 1

    def test_save_and_restore_context(self):
        """Test context persistence and restoration."""
        # Create mock storage manager
        storage_manager = Mock()
        storage_manager.file_storage = Mock()

        manager = ConversationContextManager(storage_manager=storage_manager)
        manager.initialize_session("test-session")
        manager.update_datacontract_context(contract_id="contract-123")
        manager.add_user_message("Test message")

        # Save context
        manager.save_context()

        # Verify save was called
        storage_manager.file_storage.write_file.assert_called_once()
        call_args = storage_manager.file_storage.write_file.call_args
        assert "contexts/test-session.json" in call_args[0][0]

        # Get saved data
        saved_data = json.loads(call_args[0][1])
        assert saved_data["session"]["session_id"] == "test-session"
        assert saved_data["datacontract"]["contract_id"] == "contract-123"

        # Test restore
        storage_manager.file_storage.read_file.return_value = call_args[0][1]

        new_manager = ConversationContextManager(storage_manager=storage_manager)
        new_manager.initialize_session("test-session")  # Need session for path
        success = new_manager.restore_context()

        assert success
        assert new_manager.session_context.session_id == "test-session"
        assert new_manager.datacontract_context.contract_id == "contract-123"
        assert len(new_manager.conversation_context.messages) == 1

    def test_clear_conversation_history(self):
        """Test clearing conversation history."""
        manager = ConversationContextManager()
        manager.initialize_session("test-session")
        manager.update_datacontract_context(contract_id="contract-123")
        manager.add_user_message("Message 1")
        manager.add_user_message("Message 2")

        manager.clear_conversation_history()

        # Conversation should be cleared
        assert len(manager.conversation_context.messages) == 0
        # But session and contract context should remain
        assert manager.session_context is not None
        assert manager.datacontract_context.contract_id == "contract-123"

    def test_reset_context(self):
        """Test resetting all context layers."""
        manager = ConversationContextManager()
        manager.initialize_session("test-session")
        manager.update_datacontract_context(contract_id="contract-123")
        manager.add_user_message("Message")

        manager.reset_context()

        # All contexts should be reset
        assert manager.session_context is None
        assert manager.datacontract_context.contract_id is None
        assert len(manager.conversation_context.messages) == 0

    def test_get_context_summary(self):
        """Test getting context summary."""
        manager = ConversationContextManager(max_context_size=1000)
        manager.initialize_session("test-session")
        manager.update_datacontract_context(
            contract_id="contract-123", current_section=ODCSSection.SCHEDULING
        )
        manager.add_user_message("Message 1")
        manager.add_assistant_message("Response 1")

        summary = manager.get_context_summary()

        assert summary["session_active"] is True
        assert summary["session_id"] == "test-session"
        assert summary["contract_id"] == "contract-123"
        assert summary["current_section"] == "scheduling"
        assert summary["message_count"] == 2
        assert summary["total_interactions"] == 2
        assert summary["context_size"] > 0
        assert summary["max_size"] == 1000
        assert "compression_needed" in summary

    def test_automatic_compression_trigger(self):
        """Test that compression triggers automatically when threshold reached."""
        manager = ConversationContextManager(
            max_context_size=500,
            compression_threshold=0.5,
            min_messages_to_keep=3,  # Lower threshold for testing
        )

        # Add messages until compression triggers
        compressed = False
        for i in range(30):
            manager.add_user_message(f"Long message content {i} " * 20)

            # Check if compression happened
            if len(manager.conversation_context.messages) <= 5:
                # Compression occurred
                if manager.conversation_context.conversation_summary is not None:
                    compressed = True
                    break

        # Verify compression happened
        assert compressed, "Compression should have been triggered"
        assert len(manager.conversation_context.messages) <= 5

    def test_context_without_storage_manager(self):
        """Test context operations without storage manager."""
        manager = ConversationContextManager(storage_manager=None)
        manager.initialize_session("test-session")

        # Save should log warning but not fail
        manager.save_context()

        # Restore should return False
        success = manager.restore_context()
        assert success is False


if __name__ == "__main__":
    pytest.main([__file__, "-v"])


class TestAdvancedCompression:
    """Test advanced compression features."""

    def test_message_importance_calculation(self):
        """Test automatic importance calculation for messages."""
        # Critical: validation error
        msg_error = ConversationMessage(
            role="assistant",
            content="Validation failed",
            timestamp=datetime.now().isoformat(),
            metadata={"validation_error": "Contract ID required"},
        )
        assert msg_error.calculate_importance() == MessageImportance.CRITICAL

        # Critical: decision
        msg_decision = ConversationMessage(
            role="user",
            content="I want to use Airflow",
            timestamp=datetime.now().isoformat(),
            metadata={"decision": "Use Airflow scheduler"},
        )
        assert msg_decision.calculate_importance() == MessageImportance.CRITICAL

        # High: validation request
        msg_validation = ConversationMessage(
            role="user",
            content="Can you validate this?",
            timestamp=datetime.now().isoformat(),
            intent="validation_request",
        )
        assert msg_validation.calculate_importance() == MessageImportance.HIGH

        # Low: greeting
        msg_greeting = ConversationMessage(
            role="user",
            content="Hello",
            timestamp=datetime.now().isoformat(),
        )
        assert msg_greeting.calculate_importance() == MessageImportance.LOW

        # Medium: normal message
        msg_normal = ConversationMessage(
            role="user",
            content="What is Contract ID?",
            timestamp=datetime.now().isoformat(),
        )
        assert msg_normal.calculate_importance() == MessageImportance.MEDIUM

    def test_semantic_compression_preserves_critical(self):
        """Test that semantic compression preserves critical messages."""
        manager = ConversationContextManager(
            max_context_size=1000,
            min_messages_to_keep=3,
            enable_semantic_compression=True,
        )

        # Add critical message (use assistant message for metadata)
        manager.add_assistant_message(
            "Set scheduler to Airflow",
            metadata={"decision": "Use Airflow"},
            importance=MessageImportance.CRITICAL,
        )

        # Add many low-importance messages
        for i in range(20):
            manager.add_user_message(f"Hello {i}", importance=MessageImportance.LOW)

        # Manually trigger compression
        manager.compress_context()

        # Critical message should be preserved
        messages = manager.conversation_context.messages
        critical_preserved = any(
            msg.importance == MessageImportance.CRITICAL for msg in messages
        )
        assert critical_preserved, "Critical message should be preserved"

    def test_intelligent_summary_generation(self):
        """Test intelligent summary with multiple information types."""
        manager = ConversationContextManager()

        # Add messages with different types of information
        manager.add_user_message(
            "What is metadata section?",
            intent="field_help",
            context={"section": "metadata"},
        )
        manager.add_assistant_message(
            "Metadata defines contract information",
            metadata={"decision": "Start with metadata section"},
        )
        manager.add_assistant_message(
            "Set Contract ID to customer_data",
            metadata={
                "configuration_change": {"field": "id", "value": "customer_data"}
            },
        )
        manager.add_assistant_message(
            "Validation failed",
            metadata={"validation_error": "Version format invalid"},
        )

        # Add more messages to trigger compression
        for i in range(10):
            manager.add_user_message(f"Message {i}")

        # Trigger compression
        manager.compress_context()

        summary = manager.conversation_context.conversation_summary
        assert summary is not None
        # Check that summary contains key information
        assert "metadata" in summary.lower()
        # Summary should contain structured information (topics, sections, etc.)
        assert "topics:" in summary.lower() or "sections:" in summary.lower()

    def test_compression_stats(self):
        """Test compression statistics tracking."""
        manager = ConversationContextManager()

        # Add messages with different importance levels
        manager.add_user_message("Critical", importance=MessageImportance.CRITICAL)
        manager.add_user_message("High", importance=MessageImportance.HIGH)
        manager.add_user_message("Medium", importance=MessageImportance.MEDIUM)
        manager.add_user_message("Low", importance=MessageImportance.LOW)

        stats = manager.get_compression_stats()

        assert stats["total_messages"] == 4
        assert stats["by_importance"]["critical"] == 1
        assert stats["by_importance"]["high"] == 1
        assert stats["by_importance"]["medium"] == 1
        assert stats["by_importance"]["low"] == 1

    def test_aggressive_compression(self):
        """Test aggressive compression for critical size reduction."""
        manager = ConversationContextManager()

        # Add many messages
        for i in range(20):
            importance = (
                MessageImportance.CRITICAL if i % 5 == 0 else MessageImportance.MEDIUM
            )
            manager.add_user_message(f"Message {i}", importance=importance)

        # Force aggressive compression to 3 messages
        manager.force_aggressive_compression(target_message_count=3)

        # Should have at most 3 messages
        assert len(manager.conversation_context.messages) <= 3

        # Should have a summary
        assert manager.conversation_context.conversation_summary is not None

        # Critical messages should be prioritized
        messages = manager.conversation_context.messages
        has_critical = any(
            msg.importance == MessageImportance.CRITICAL for msg in messages
        )
        assert has_critical or len(messages) == 3

    def test_topic_extraction(self):
        """Test topic extraction from messages."""
        manager = ConversationContextManager()

        messages = [
            ConversationMessage(
                role="user",
                content="Help with validation",
                timestamp=datetime.now().isoformat(),
                intent="validation_request",
                context={"section": "metadata"},
            ),
            ConversationMessage(
                role="assistant",
                content="Here's an example",
                timestamp=datetime.now().isoformat(),
                intent="example_request",
            ),
            ConversationMessage(
                role="user",
                content="Show me validation rules",
                timestamp=datetime.now().isoformat(),
            ),
        ]

        topics = manager._extract_topics(messages)

        assert "validation_request" in topics
        assert "example_request" in topics
        assert "section_metadata" in topics
        assert topics["validation"] >= 1  # From content

    def test_decision_extraction(self):
        """Test decision extraction from messages."""
        manager = ConversationContextManager()

        messages = [
            ConversationMessage(
                role="user",
                content="I want to use Airflow",
                timestamp=datetime.now().isoformat(),
                metadata={"decision": "Use Airflow scheduler"},
            ),
            ConversationMessage(
                role="assistant",
                content="Setting scheduler",
                timestamp=datetime.now().isoformat(),
                metadata={
                    "configuration_change": {
                        "field": "scheduler",
                        "value": "Airflow",
                    }
                },
            ),
        ]

        decisions = manager._extract_decisions(messages)

        assert len(decisions) >= 2
        assert any("Airflow" in d for d in decisions)

    def test_error_extraction(self):
        """Test error extraction from messages."""
        manager = ConversationContextManager()

        messages = [
            ConversationMessage(
                role="assistant",
                content="Validation failed: Contract ID required",
                timestamp=datetime.now().isoformat(),
                metadata={"validation_error": "Contract ID required"},
            ),
            ConversationMessage(
                role="assistant",
                content="Error: Invalid version format",
                timestamp=datetime.now().isoformat(),
            ),
        ]

        errors = manager._extract_errors(messages)

        assert len(errors) >= 2
        assert any("Contract ID" in e for e in errors)
        assert any("Invalid" in e or "version" in e for e in errors)

    def test_section_extraction(self):
        """Test ODCS section extraction from messages."""
        manager = ConversationContextManager()

        messages = [
            ConversationMessage(
                role="user",
                content="Help with metadata section",
                timestamp=datetime.now().isoformat(),
                context={"section": "metadata"},
            ),
            ConversationMessage(
                role="user",
                content="Now working on scheduling",
                timestamp=datetime.now().isoformat(),
                intent="section_scheduling",
            ),
            ConversationMessage(
                role="user",
                content="Configure technical_ingestion settings",
                timestamp=datetime.now().isoformat(),
            ),
        ]

        sections = manager._extract_sections(messages)

        assert "metadata" in sections
        assert "scheduling" in sections
        assert "technical_ingestion" in sections

    def test_compression_with_semantic_disabled(self):
        """Test compression works with semantic compression disabled."""
        manager = ConversationContextManager(
            max_context_size=1000,
            min_messages_to_keep=3,
            enable_semantic_compression=False,
        )

        # Add many messages
        for i in range(15):
            manager.add_user_message(f"Message {i}")

        # Trigger compression
        manager.compress_context()

        # Should keep recent messages
        assert len(manager.conversation_context.messages) <= 5
        # Should have summary
        assert manager.conversation_context.conversation_summary is not None

    def test_importance_override(self):
        """Test that importance can be manually overridden."""
        manager = ConversationContextManager(enable_semantic_compression=True)

        # Add message with manual importance override
        manager.add_user_message(
            "This is critical",
            importance=MessageImportance.CRITICAL,
        )

        messages = manager.conversation_context.messages
        assert len(messages) == 1
        assert messages[0].importance == MessageImportance.CRITICAL

    def test_compression_preserves_chronological_order(self):
        """Test that compression maintains chronological message order."""
        manager = ConversationContextManager(min_messages_to_keep=2)

        # Add messages with timestamps
        for i in range(10):
            manager.add_user_message(
                f"Message {i}",
                importance=(
                    MessageImportance.CRITICAL if i % 3 == 0 else MessageImportance.LOW
                ),
            )

        # Trigger compression
        manager.compress_context()

        # Check chronological order
        messages = manager.conversation_context.messages
        timestamps = [msg.timestamp for msg in messages]
        assert timestamps == sorted(
            timestamps
        ), "Messages should be in chronological order"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
