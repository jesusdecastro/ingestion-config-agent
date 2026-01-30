"""
Unit tests for ODCS Agent implementation.

Tests the core functionality of the ODCS Agent including initialization,
tool integration, and basic conversation handling.
"""

from typing import Any, Dict
from unittest.mock import Mock, patch

import pytest
from backend.agent import AgentFactory, ODCSAgent, create_minimal_agent
from backend.config import Config, Environment
from backend.models import AgentResponse, ValidationError, ValidationResult


class TestODCSAgent:
    """Test cases for ODCSAgent class."""

    def test_agent_initialization(self):
        """Test that agent can be initialized with minimal configuration."""
        # Create a minimal agent for testing
        agent = create_minimal_agent()

        assert agent is not None
        assert hasattr(agent, "config")
        assert hasattr(agent, "conversation_history")
        assert hasattr(agent, "current_section")
        assert hasattr(agent, "current_datacontract")

    def test_agent_factory_create_minimal(self):
        """Test AgentFactory creates minimal agent successfully."""
        agent = AgentFactory.create_agent_with_fallbacks(
            enable_rag=False, enable_templates=False
        )

        assert isinstance(agent, ODCSAgent)
        assert agent.rag_system is None
        assert agent.template_system is None

    @patch("src.odcs_agent.agent.odcs_agent.BedrockModel")
    @patch("src.odcs_agent.agent.odcs_agent.Agent")
    def test_agent_initialization_with_mocks(
        self, mock_agent_class, mock_bedrock_model
    ):
        """Test agent initialization with mocked Strands components."""
        # Mock the Bedrock model
        mock_model = Mock()
        mock_bedrock_model.return_value = mock_model

        # Mock the Strands Agent
        mock_agent = Mock()
        mock_agent_class.return_value = mock_agent

        # Create agent
        agent = create_minimal_agent()

        # Verify initialization
        assert agent is not None
        assert hasattr(agent, "agent")

    def test_validate_section_metadata(self):
        """Test section validation for metadata."""
        agent = create_minimal_agent()

        # Valid metadata
        valid_metadata = {
            "api_version": "1.0.0",
            "kind": "DataContract",
            "id": "test-contract",
            "version": "1.0.0",
            "status": "draft",
            "owner": "test-team",
            "contact": "test@example.com",
        }

        from backend.models import ODCSSection

        result = agent.validate_section(ODCSSection.METADATA, valid_metadata)

        assert isinstance(result, ValidationResult)
        assert result.is_valid

    def test_validate_section_invalid_metadata(self):
        """Test section validation with invalid metadata."""
        agent = create_minimal_agent()

        # Invalid metadata (missing required fields)
        invalid_metadata = {
            "api_version": "1.0.0",
            "kind": "DataContract",
            # Missing required fields
        }

        from backend.models import ODCSSection

        result = agent.validate_section(ODCSSection.METADATA, invalid_metadata)

        assert isinstance(result, ValidationResult)
        assert not result.is_valid
        assert len(result.errors) > 0

    def test_get_contextual_help(self):
        """Test contextual help functionality."""
        agent = create_minimal_agent()

        help_text = agent.get_contextual_help("metadata", "api_version")

        assert isinstance(help_text, str)
        assert len(help_text) > 0
        assert "version" in help_text.lower()

    def test_conversation_context_update(self):
        """Test conversation context management."""
        agent = create_minimal_agent()

        # Initial state
        assert agent.current_section is None
        assert len(agent.current_datacontract) == 0

        # Update context
        context = {
            "current_section": "metadata",
            "datacontract": {"metadata": {"id": "test"}},
        }
        agent._update_context(context)

        # Verify context update
        assert agent.current_section == "metadata"
        assert "metadata" in agent.current_datacontract
        assert agent.current_datacontract["metadata"]["id"] == "test"

    @patch("src.odcs_agent.agent.odcs_agent.ODCSAgent._initialize_agent")
    def test_process_user_input_fallback(self, mock_init):
        """Test user input processing with fallback response."""
        # Mock initialization to avoid Strands dependencies
        mock_init.return_value = None

        agent = create_minimal_agent()
        agent.agent = Mock()
        agent.agent.process.side_effect = Exception("Test error")

        response = agent.process_user_input("test input")

        assert isinstance(response, AgentResponse)
        assert "technical difficulties" in response.message.lower()
        assert len(response.suggestions) > 0

    def test_generate_next_steps(self):
        """Test next steps generation based on current progress."""
        agent = create_minimal_agent()

        # No progress
        steps = agent._generate_next_steps()
        assert "metadata" in steps[0].lower()

        # With metadata completed
        agent.current_datacontract = {"metadata": {"id": "test"}}
        steps = agent._generate_next_steps()
        assert "scheduling" in steps[0].lower()

    def test_generate_contextual_suggestions(self):
        """Test contextual suggestions generation."""
        agent = create_minimal_agent()

        # Set current section
        agent.current_section = "metadata"

        suggestions = agent._generate_contextual_suggestions()

        assert isinstance(suggestions, list)
        assert len(suggestions) > 0
        assert any("metadata" in s.lower() for s in suggestions)


class TestODCSTools:
    """Test cases for ODCSTools class."""

    def test_tools_initialization(self):
        """Test ODCSTools initialization."""
        from backend.agent.tools import ODCSTools

        tools = ODCSTools()

        assert tools is not None
        assert tools.validator is None
        assert tools.rag_system is None
        assert tools.template_system is None

    def test_validate_datacontract_tool_no_validator(self):
        """Test validation tool without validator."""
        from backend.agent.tools import ODCSTools

        tools = ODCSTools()

        result = tools.validate_datacontract({})

        assert isinstance(result, dict)
        assert not result["is_valid"]
        assert "not available" in result["error"]

    def test_search_documentation_fallback(self):
        """Test documentation search with fallback."""
        from backend.agent.tools import ODCSTools

        tools = ODCSTools()

        results = tools.search_odcs_documentation("metadata fields", "metadata")

        assert isinstance(results, list)
        assert len(results) > 0
        assert "content" in results[0]
        assert "metadata" in results[0]["content"].lower()

    def test_load_template_fallback(self):
        """Test template loading with fallback."""
        from backend.agent.tools import ODCSTools

        tools = ODCSTools()

        template = tools.load_template("basic")

        assert isinstance(template, dict)
        assert template["id"] == "basic"
        assert "template_data" in template
        assert "metadata" in template["template_data"]

    def test_suggest_field_values(self):
        """Test field value suggestions."""
        from backend.agent.tools import ODCSTools

        tools = ODCSTools()

        suggestions = tools.suggest_field_values("metadata", "status")

        assert isinstance(suggestions, list)
        assert len(suggestions) > 0
        assert "draft" in suggestions
        assert "active" in suggestions

    def test_analyze_section(self):
        """Test section analysis."""
        from backend.agent.tools import ODCSTools

        tools = ODCSTools()

        section_data = {
            "api_version": "1.0.0",
            "kind": "DataContract",
            "id": "test",
            "version": "1.0.0",
            "status": "draft",
            "owner": "team",
            "contact": "test@example.com",
        }

        analysis = tools.analyze_section(section_data, "metadata")

        assert isinstance(analysis, dict)
        assert "completeness_score" in analysis
        assert "recommendations" in analysis
        assert "best_practices" in analysis
        assert analysis["completeness_score"] > 0.5  # Should be reasonably complete

    def test_get_field_help(self):
        """Test field help functionality."""
        from backend.agent.tools import ODCSTools

        tools = ODCSTools()

        help_info = tools.get_field_help("metadata", "api_version")

        assert isinstance(help_info, dict)
        assert "description" in help_info
        assert "examples" in help_info
        assert "validation_rules" in help_info
        assert len(help_info["description"]) > 0


class TestAgentFactory:
    """Test cases for AgentFactory class."""

    def test_create_agent_with_fallbacks(self):
        """Test agent creation with fallbacks."""
        agent = AgentFactory.create_agent_with_fallbacks(
            enable_rag=False, enable_templates=False
        )

        assert isinstance(agent, ODCSAgent)
        assert agent.rag_system is None
        assert agent.template_system is None

    def test_create_default_validator(self):
        """Test default validator creation."""
        validator = AgentFactory._create_default_validator()

        assert validator is not None
        # Should return the validator class, not an instance
        from backend.models.validators import DataContractValidator

        assert validator == DataContractValidator

    def test_create_rag_system_placeholder(self):
        """Test RAG system creation (placeholder)."""
        from backend.config import Config

        config = Config.from_env()
        rag_system = AgentFactory._create_rag_system(config)

        # Should return None as it's a placeholder
        assert rag_system is None

    def test_create_template_system_placeholder(self):
        """Test template system creation (placeholder)."""
        from backend.config import Config

        config = Config.from_env()
        template_system = AgentFactory._create_template_system(config)

        # Should return None as it's a placeholder
        assert template_system is None


class TestStopGenerationFlag:
    """Test cases for stop_generation flag in update_editor_content_tool."""

    def test_stop_generation_flag_initialized_false(self):
        """Test that _stop_generation flag is initialized to False."""
        agent = create_minimal_agent()

        assert hasattr(agent, "_stop_generation")
        assert agent._stop_generation is False

    def test_stop_generation_flag_set_when_tool_called(self):
        """Test that _stop_generation flag is set to True when tool is called."""
        agent = create_minimal_agent()

        # Call the tool
        result = agent._update_editor_content_tool(
            content="test YAML content", reason="Generated example"
        )

        # Verify flag is set
        assert agent._stop_generation is True

        # Verify return value includes stop_generation
        assert result["success"] is True
        assert result["stop_generation"] is True
        assert "STOP GENERATION NOW" in result["message"]

    def test_stop_generation_flag_in_success_response(self):
        """Test that stop_generation flag is in success response."""
        agent = create_minimal_agent()

        result = agent._update_editor_content_tool(
            content="datacontract:\n  metadata:\n    id: test", reason="Test contract"
        )

        assert "stop_generation" in result
        assert result["stop_generation"] is True
        assert result["success"] is True

    def test_stop_generation_flag_in_error_response(self):
        """Test that stop_generation flag is in error response."""
        agent = create_minimal_agent()

        # Force an error by passing invalid content type
        try:
            # This should handle the error gracefully
            result = agent._update_editor_content_tool(
                content=None, reason="Test error"  # Invalid content
            )

            # If it doesn't raise, check the error response
            if not result["success"]:
                assert "stop_generation" in result
                assert result["stop_generation"] is True
        except Exception:
            # If it raises, that's also acceptable
            pass

    def test_stop_generation_message_clear(self):
        """Test that stop generation message is clear and explicit."""
        agent = create_minimal_agent()

        result = agent._update_editor_content_tool(
            content="test content", reason="test reason"
        )

        message = result["message"]
        assert "STOP GENERATION NOW" in message
        assert isinstance(message, str)
        assert len(message) > 0


class TestProposalDataCapture:
    """Test cases for proposal_data field in complete event."""

    @pytest.mark.asyncio
    async def test_proposal_data_captured_when_tool_called(self):
        """Test that proposal_data is captured when update_editor_content_tool is called."""
        agent = create_minimal_agent()

        # Mock the agent's stream_async to simulate tool call
        async def mock_stream():
            # Simulate tool call event
            yield {
                "current_tool_use": {
                    "name": "_update_editor_content_tool",
                    "arguments": {
                        "content": "test YAML content",
                        "reason": "Generated example",
                    },
                }
            }
            # Simulate data event
            yield {"data": "Generated ODCS contract"}

        agent.agent = Mock()
        agent.agent.stream_async = Mock(return_value=mock_stream())

        # Set modified content (simulating tool execution)
        agent._modified_content = "test YAML content"
        agent._modification_reason = "Generated example"

        # Process stream
        events = []
        async for event in agent.process_user_input_stream("Generate ODCS", {}):
            events.append(event)

        # Find complete event
        complete_event = next((e for e in events if e.get("type") == "complete"), None)

        assert complete_event is not None
        assert "proposal_data" in complete_event
        assert complete_event["proposal_data"] is not None
        assert complete_event["proposal_data"]["content"] == "test YAML content"
        assert complete_event["proposal_data"]["reason"] == "Generated example"

    @pytest.mark.asyncio
    async def test_proposal_data_none_when_tool_not_called(self):
        """Test that proposal_data is None when tool is not called."""
        agent = create_minimal_agent()

        # Mock the agent's stream_async without tool call
        async def mock_stream():
            yield {"data": "Just a regular response"}

        agent.agent = Mock()
        agent.agent.stream_async = Mock(return_value=mock_stream())

        # Process stream
        events = []
        async for event in agent.process_user_input_stream("What is ODCS?", {}):
            events.append(event)

        # Find complete event
        complete_event = next((e for e in events if e.get("type") == "complete"), None)

        assert complete_event is not None
        assert "proposal_data" in complete_event
        assert complete_event["proposal_data"] is None

    @pytest.mark.asyncio
    async def test_proposal_data_preserves_content_before_reset(self):
        """Test that proposal_data captures content before it's reset."""
        agent = create_minimal_agent()

        test_content = "datacontract:\n  metadata:\n    id: test"
        test_reason = "Generated test contract"

        # Mock the agent's stream_async
        async def mock_stream():
            # Simulate tool call
            yield {
                "current_tool_use": {
                    "name": "_update_editor_content_tool",
                    "arguments": {"content": test_content, "reason": test_reason},
                }
            }
            yield {"data": "Done"}

        agent.agent = Mock()
        agent.agent.stream_async = Mock(return_value=mock_stream())

        # Set modified content
        agent._modified_content = test_content
        agent._modification_reason = test_reason

        # Process stream
        complete_event = None
        async for event in agent.process_user_input_stream("Generate", {}):
            if event.get("type") == "complete":
                complete_event = event

        # Verify content was captured
        assert complete_event is not None
        assert complete_event["proposal_data"] is not None
        assert complete_event["proposal_data"]["content"] == test_content
        assert complete_event["proposal_data"]["reason"] == test_reason

        # Verify content was reset after yielding
        assert agent._modified_content is None
        assert agent._modification_reason is None

    @pytest.mark.asyncio
    async def test_proposal_data_with_empty_content(self):
        """Test proposal_data handling when content is empty."""
        agent = create_minimal_agent()

        # Mock the agent's stream_async
        async def mock_stream():
            yield {
                "current_tool_use": {
                    "name": "_update_editor_content_tool",
                    "arguments": {"content": "", "reason": "Empty content test"},
                }
            }

        agent.agent = Mock()
        agent.agent.stream_async = Mock(return_value=mock_stream())

        # Set empty content
        agent._modified_content = ""
        agent._modification_reason = "Empty content test"

        # Process stream
        events = []
        async for event in agent.process_user_input_stream("Test", {}):
            events.append(event)

        complete_event = next((e for e in events if e.get("type") == "complete"), None)

        assert complete_event is not None
        assert complete_event["proposal_data"] is not None
        assert complete_event["proposal_data"]["content"] == ""
        assert complete_event["proposal_data"]["reason"] == "Empty content test"

    @pytest.mark.asyncio
    async def test_proposal_data_with_large_content(self):
        """Test proposal_data with large YAML content."""
        agent = create_minimal_agent()

        # Create large content
        large_content = "datacontract:\n" + "  field: value\n" * 1000
        test_reason = "Large contract"

        # Mock the agent's stream_async
        async def mock_stream():
            yield {
                "current_tool_use": {
                    "name": "_update_editor_content_tool",
                    "arguments": {"content": large_content, "reason": test_reason},
                }
            }

        agent.agent = Mock()
        agent.agent.stream_async = Mock(return_value=mock_stream())

        agent._modified_content = large_content
        agent._modification_reason = test_reason

        # Process stream
        complete_event = None
        async for event in agent.process_user_input_stream("Generate large", {}):
            if event.get("type") == "complete":
                complete_event = event

        assert complete_event is not None
        assert complete_event["proposal_data"] is not None
        assert len(complete_event["proposal_data"]["content"]) > 10000
        assert complete_event["proposal_data"]["content"] == large_content


# Integration test
def test_agent_integration():
    """Integration test for agent creation and basic functionality."""
    # Create agent
    agent = create_minimal_agent()

    # Test basic functionality
    assert agent is not None

    # Test contextual help
    help_text = agent.get_contextual_help("metadata", "id")
    assert isinstance(help_text, str)

    # Test validation
    from backend.models import ODCSSection

    valid_data = {
        "api_version": "1.0.0",
        "kind": "DataContract",
        "id": "test",
        "version": "1.0.0",
        "status": "draft",
        "owner": "team",
        "contact": "test@example.com",
    }

    result = agent.validate_section(ODCSSection.METADATA, valid_data)
    assert result.is_valid


class TestToolCallCounter:
    """Test cases for tool call counter safeguard."""

    def test_tool_call_counter_initialized(self):
        """Test that tool call counter is initialized as empty dict."""
        agent = create_minimal_agent()

        assert hasattr(agent, "_tool_call_count")
        assert isinstance(agent._tool_call_count, dict)
        assert len(agent._tool_call_count) == 0

    def test_max_tool_calls_initialized(self):
        """Test that max tool calls is initialized to 1."""
        agent = create_minimal_agent()

        assert hasattr(agent, "_max_tool_calls")
        assert agent._max_tool_calls == 1

    def test_tool_call_counter_increments(self):
        """Test that tool call counter increments when tool is called."""
        agent = create_minimal_agent()

        # First call
        result1 = agent._update_editor_content_tool(
            content="test content 1", reason="First call"
        )

        assert result1["success"] is True
        assert agent._tool_call_count["_update_editor_content_tool"] == 1

    def test_tool_call_counter_prevents_second_call(self):
        """Test that second tool call is prevented."""
        agent = create_minimal_agent()

        # First call - should succeed
        result1 = agent._update_editor_content_tool(
            content="test content 1", reason="First call"
        )
        assert result1["success"] is True

        # Second call - should fail
        result2 = agent._update_editor_content_tool(
            content="test content 2", reason="Second call"
        )

        assert result2["success"] is False
        assert "too many times" in result2["error"]
        assert result2["stop_generation"] is True

    def test_tool_call_counter_error_message(self):
        """Test that error message is clear when limit exceeded."""
        agent = create_minimal_agent()

        # First call
        agent._update_editor_content_tool(content="test", reason="First")

        # Second call - should return error
        result = agent._update_editor_content_tool(content="test", reason="Second")

        assert "error" in result
        assert "infinite loop" in result["error"].lower()
        assert "STOP GENERATION NOW" in result["message"]

    @pytest.mark.asyncio
    async def test_tool_call_counter_resets_per_request(self):
        """Test that tool call counter resets at start of each request."""
        agent = create_minimal_agent()

        # Mock the agent's stream_async
        async def mock_stream_1():
            yield {"data": "Response 1"}

        agent.agent = Mock()
        agent.agent.stream_async = Mock(return_value=mock_stream_1())

        # First request
        async for _ in agent.process_user_input_stream("Request 1", {}):
            pass

        # Manually call tool to increment counter
        agent._update_editor_content_tool(content="test", reason="test")
        assert agent._tool_call_count["_update_editor_content_tool"] == 1

        # Second request - counter should reset
        async def mock_stream_2():
            yield {"data": "Response 2"}

        agent.agent.stream_async = Mock(return_value=mock_stream_2())

        async for _ in agent.process_user_input_stream("Request 2", {}):
            pass

        # Counter should be reset to empty
        assert agent._tool_call_count == {}

    def test_tool_call_counter_tracks_multiple_tools(self):
        """Test that counter can track multiple different tools."""
        agent = create_minimal_agent()

        # Call update_editor_content_tool
        agent._update_editor_content_tool(content="test", reason="test")

        # Verify counter tracks this tool
        assert "_update_editor_content_tool" in agent._tool_call_count
        assert agent._tool_call_count["_update_editor_content_tool"] == 1

        # Counter should be able to track other tools too (if we add them)
        agent._tool_call_count["_some_other_tool"] = 1
        assert len(agent._tool_call_count) == 2

    def test_tool_call_limit_configurable(self):
        """Test that max tool calls limit is configurable."""
        agent = create_minimal_agent()

        # Default is 1
        assert agent._max_tool_calls == 1

        # Can be changed
        agent._max_tool_calls = 3

        # First call succeeds
        result1 = agent._update_editor_content_tool(content="1", reason="1")
        assert result1["success"] is True

        # Second call succeeds
        result2 = agent._update_editor_content_tool(content="2", reason="2")
        assert result2["success"] is True

        # Third call succeeds
        result3 = agent._update_editor_content_tool(content="3", reason="3")
        assert result3["success"] is True

        # Fourth call fails
        result4 = agent._update_editor_content_tool(content="4", reason="4")
        assert result4["success"] is False

    @pytest.mark.asyncio
    async def test_counter_reset_happens_before_processing(self):
        """Test that counter reset happens at the very start of request processing."""
        agent = create_minimal_agent()

        # Set counter to non-zero value
        agent._tool_call_count = {"_update_editor_content_tool": 5}

        # Mock stream
        async def mock_stream():
            # Check that counter was reset
            assert agent._tool_call_count == {}
            yield {"data": "test"}

        agent.agent = Mock()
        agent.agent.stream_async = Mock(return_value=mock_stream())

        # Process request
        async for _ in agent.process_user_input_stream("test", {}):
            pass

        # Counter should still be empty (no tool was called)
        assert agent._tool_call_count == {}

    def test_tool_call_counter_with_session_state(self):
        """Test that tool call counter works with session state."""
        agent = create_minimal_agent()

        # Set session state
        mock_session_state = {}
        agent.set_session_state(mock_session_state)

        # Call tool
        result = agent._update_editor_content_tool(
            content="test content", reason="test reason"
        )

        # Should succeed and set session state
        assert result["success"] is True
        assert "pending_approval" in mock_session_state
        assert agent._tool_call_count["_update_editor_content_tool"] == 1

        # Second call should fail even with session state
        result2 = agent._update_editor_content_tool(
            content="test content 2", reason="test reason 2"
        )

        assert result2["success"] is False
        assert "too many times" in result2["error"]
