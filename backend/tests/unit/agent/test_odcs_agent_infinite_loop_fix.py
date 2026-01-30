"""
Unit tests for ODCS Agent infinite loop fix (Task 3.1).

Tests the tool call counter, event structure, content capture, and stop_generation flag.
"""

from typing import Any
from unittest.mock import AsyncMock, Mock, patch

import pytest


class TestToolCallCounter:
    """Test tool call counter safeguard (prevents infinite loops)."""

    def test_tool_call_counter_initialized(self):
        """Test that tool call counter is initialized in __init__."""
        from backend.agent.odcs_agent import ODCSAgent

        agent = ODCSAgent()

        assert hasattr(agent, "_tool_call_count")
        assert isinstance(agent._tool_call_count, dict)
        assert agent._tool_call_count == {}

    def test_max_tool_calls_initialized(self):
        """Test that max tool calls limit is set to 1."""
        from backend.agent.odcs_agent import ODCSAgent

        agent = ODCSAgent()

        assert hasattr(agent, "_max_tool_calls")
        assert agent._max_tool_calls == 1

    def test_tool_call_counter_increments(self):
        """Test that tool call counter increments when tool is called."""
        from backend.agent.odcs_agent import ODCSAgent

        agent = ODCSAgent()

        # Call the tool
        result = agent._update_editor_content_tool(
            content="test content", reason="test reason"
        )

        # Verify counter incremented
        assert "_update_editor_content_tool" in agent._tool_call_count
        assert agent._tool_call_count["_update_editor_content_tool"] == 1
        assert result["success"] is True

    def test_tool_call_counter_prevents_second_call(self):
        """Test that tool call counter prevents calling tool twice."""
        from backend.agent.odcs_agent import ODCSAgent

        agent = ODCSAgent()

        # First call succeeds
        result1 = agent._update_editor_content_tool(
            content="first content", reason="first reason"
        )
        assert result1["success"] is True

        # Second call fails
        result2 = agent._update_editor_content_tool(
            content="second content", reason="second reason"
        )
        assert result2["success"] is False
        assert "too many times" in result2["error"].lower()
        assert result2["stop_generation"] is True

    def test_tool_call_counter_resets_per_request(self):
        """Test that tool call counter resets at start of each request."""
        from backend.agent.odcs_agent import ODCSAgent

        agent = ODCSAgent()

        # First request
        agent._tool_call_count["_update_editor_content_tool"] = 1

        # Simulate new request by resetting counter
        agent._tool_call_count = {}

        # Tool should work again
        result = agent._update_editor_content_tool(
            content="new request content", reason="new request"
        )
        assert result["success"] is True
        assert agent._tool_call_count["_update_editor_content_tool"] == 1

    def test_tool_call_counter_logs_error_on_limit(self):
        """Test that exceeding tool call limit logs an error."""
        from backend.agent.odcs_agent import ODCSAgent

        agent = ODCSAgent()

        # First call
        agent._update_editor_content_tool(content="content1", reason="reason1")

        # Second call should log error
        with patch("src.odcs_agent.agent.odcs_agent.logger") as mock_logger:
            result = agent._update_editor_content_tool(
                content="content2", reason="reason2"
            )

            # Verify error was logged
            mock_logger.error.assert_called_once()
            assert "too many times" in mock_logger.error.call_args[0][0].lower()
            assert result["success"] is False


class TestEventStructure:
    """Test event structure with proposal_data field."""

    @pytest.mark.asyncio
    async def test_event_has_proposal_data_field(self):
        """Test that complete event contains proposal_data field."""
        from backend.agent.odcs_agent import ODCSAgent

        agent = ODCSAgent()

        # Mock the agent's stream_async to return events
        async def mock_stream(*args, **kwargs):
            yield {"type": "text", "data": "Generating contract..."}
            # Don't yield complete - let process_user_input_stream do it

        # Mock _parse_agent_response to avoid errors
        with (
            patch.object(agent.agent, "stream_async", side_effect=mock_stream),
            patch.object(
                agent,
                "_parse_agent_response",
                return_value=Mock(message="test", suggestions=[], next_steps=[]),
            ),
        ):
            events = []
            async for event in agent.process_user_input_stream(
                "Generate ODCS", context={}
            ):
                events.append(event)

            # Find complete event (should be the last one from process_user_input_stream)
            complete_events = [e for e in events if e.get("type") == "complete"]
            assert len(complete_events) > 0

            # Check the LAST complete event (from process_user_input_stream)
            complete_event = complete_events[-1]
            assert "proposal_data" in complete_event

    @pytest.mark.asyncio
    async def test_proposal_data_contains_content_and_reason(self):
        """Test that proposal_data contains content and reason fields."""
        from backend.agent.odcs_agent import ODCSAgent

        agent = ODCSAgent()

        # Set modified content BEFORE the mock stream
        test_content = "datacontract:\n  metadata:\n    name: test"
        test_reason = "Generated example ODCS contract"

        # Mock stream to trigger tool call
        async def mock_stream(*args, **kwargs):
            # Set content before yielding tool_use event
            agent._modified_content = test_content
            agent._modification_reason = test_reason

            yield {
                "type": "tool_use",
                "current_tool_use": {"name": "_update_editor_content_tool"},
            }
            # Don't yield complete - let process_user_input_stream do it

        # Mock _parse_agent_response to avoid errors
        with (
            patch.object(agent.agent, "stream_async", side_effect=mock_stream),
            patch.object(
                agent,
                "_parse_agent_response",
                return_value=Mock(message="test", suggestions=[], next_steps=[]),
            ),
        ):
            events = []
            async for event in agent.process_user_input_stream(
                "Generate ODCS", context={}
            ):
                events.append(event)

            # Find complete event (should be the last one from process_user_input_stream)
            complete_events = [e for e in events if e.get("type") == "complete"]
            # Check the LAST complete event (from process_user_input_stream)
            complete_event = complete_events[-1]

            # Verify proposal_data structure
            proposal_data = complete_event.get("proposal_data")
            assert proposal_data is not None
            assert "content" in proposal_data
            assert "reason" in proposal_data
            assert proposal_data["content"] == test_content
            assert proposal_data["reason"] == test_reason

    @pytest.mark.asyncio
    async def test_proposal_data_is_none_when_no_tool_call(self):
        """Test that proposal_data is None when tool is not called."""
        from backend.agent.odcs_agent import ODCSAgent

        agent = ODCSAgent()

        # Mock stream without tool call
        async def mock_stream(*args, **kwargs):
            yield {"type": "text", "data": "Just a response"}
            # Don't yield complete - let process_user_input_stream do it

        # Mock _parse_agent_response to avoid errors
        with (
            patch.object(agent.agent, "stream_async", side_effect=mock_stream),
            patch.object(
                agent,
                "_parse_agent_response",
                return_value=Mock(message="test", suggestions=[], next_steps=[]),
            ),
        ):
            events = []
            async for event in agent.process_user_input_stream(
                "What is ODCS?", context={}
            ):
                events.append(event)

            # Find complete event (should be the last one from process_user_input_stream)
            complete_events = [e for e in events if e.get("type") == "complete"]
            # Check the LAST complete event (from process_user_input_stream)
            complete_event = complete_events[-1]

            # Verify proposal_data is None
            proposal_data = complete_event.get("proposal_data")
            assert proposal_data is None


class TestContentCapture:
    """Test content capture before reset."""

    @pytest.mark.asyncio
    async def test_content_captured_before_reset(self):
        """Test that content is captured immediately when tool is called."""
        from backend.agent.odcs_agent import ODCSAgent

        agent = ODCSAgent()

        test_content = "datacontract:\n  version: 1.0"
        test_reason = "Initial contract"

        # Mock stream with tool call event
        async def mock_stream(*args, **kwargs):
            # Set content before yielding tool_use event
            agent._modified_content = test_content
            agent._modification_reason = test_reason

            yield {
                "type": "tool_use",
                "current_tool_use": {
                    "name": "_update_editor_content_tool",
                    "arguments": {"content": test_content, "reason": test_reason},
                },
            }
            # Don't yield complete - let process_user_input_stream do it

        # Mock _parse_agent_response to avoid errors
        with (
            patch.object(agent.agent, "stream_async", side_effect=mock_stream),
            patch.object(
                agent,
                "_parse_agent_response",
                return_value=Mock(message="test", suggestions=[], next_steps=[]),
            ),
        ):
            events = []
            async for event in agent.process_user_input_stream(
                "Generate ODCS", context={}
            ):
                events.append(event)

            # Find complete event (should be the last one from process_user_input_stream)
            complete_events = [e for e in events if e.get("type") == "complete"]
            # Check the LAST complete event (from process_user_input_stream)
            complete_event = complete_events[-1]

            # Verify content was captured
            proposal_data = complete_event.get("proposal_data")
            assert proposal_data is not None
            assert proposal_data["content"] == test_content
            assert proposal_data["reason"] == test_reason

    @pytest.mark.asyncio
    async def test_content_reset_after_complete_event(self):
        """Test that content is reset after complete event is yielded."""
        from backend.agent.odcs_agent import ODCSAgent

        agent = ODCSAgent()

        # Set initial content
        agent._modified_content = "test content"
        agent._modification_reason = "test reason"

        # Mock stream
        async def mock_stream(*args, **kwargs):
            yield {"type": "complete"}

        # Mock _parse_agent_response to avoid errors
        with (
            patch.object(agent.agent, "stream_async", side_effect=mock_stream),
            patch.object(
                agent,
                "_parse_agent_response",
                return_value=Mock(message="test", suggestions=[], next_steps=[]),
            ),
        ):
            async for event in agent.process_user_input_stream("test", context={}):
                pass

            # Verify content was reset
            assert agent._modified_content is None
            assert agent._modification_reason is None

    def test_tool_stores_content_in_agent_state(self):
        """Test that tool stores content in agent state."""
        from backend.agent.odcs_agent import ODCSAgent

        agent = ODCSAgent()

        test_content = "datacontract:\n  metadata:\n    id: test"
        test_reason = "Created test contract"

        # Call tool
        result = agent._update_editor_content_tool(
            content=test_content, reason=test_reason
        )

        # Verify content stored
        assert agent._modified_content == test_content
        assert agent._modification_reason == test_reason
        assert result["success"] is True


class TestStopGenerationFlag:
    """Test stop_generation flag functionality."""

    def test_stop_generation_flag_initialized(self):
        """Test that stop_generation flag is initialized to False."""
        from backend.agent.odcs_agent import ODCSAgent

        agent = ODCSAgent()

        assert hasattr(agent, "_stop_generation")
        assert agent._stop_generation is False

    def test_tool_sets_stop_generation_flag(self):
        """Test that tool sets stop_generation flag to True."""
        from backend.agent.odcs_agent import ODCSAgent

        agent = ODCSAgent()

        # Call tool
        result = agent._update_editor_content_tool(
            content="test content", reason="test reason"
        )

        # Verify flag set
        assert agent._stop_generation is True
        assert result["stop_generation"] is True

    def test_tool_returns_stop_generation_in_response(self):
        """Test that tool returns stop_generation: True in response."""
        from backend.agent.odcs_agent import ODCSAgent

        agent = ODCSAgent()

        result = agent._update_editor_content_tool(
            content="test content", reason="test reason"
        )

        # Verify response structure
        assert "stop_generation" in result
        assert result["stop_generation"] is True
        assert "STOP GENERATION NOW" in result["message"]

    def test_tool_returns_stop_message(self):
        """Test that tool returns clear STOP message."""
        from backend.agent.odcs_agent import ODCSAgent

        agent = ODCSAgent()

        result = agent._update_editor_content_tool(
            content="test content", reason="test reason"
        )

        # Verify message contains STOP instruction
        message = result["message"]
        assert "STOP" in message.upper()
        assert "GENERATION" in message.upper()
        assert "NOW" in message.upper()

    def test_tool_returns_content_length(self):
        """Test that tool returns content length in response."""
        from backend.agent.odcs_agent import ODCSAgent

        agent = ODCSAgent()

        test_content = "datacontract:\n  metadata:\n    id: test-contract"
        result = agent._update_editor_content_tool(
            content=test_content, reason="test reason"
        )

        # Verify content length returned
        assert "content_length" in result
        assert result["content_length"] == len(test_content)

    def test_tool_error_also_sets_stop_generation(self):
        """Test that tool sets stop_generation even on error."""
        from backend.agent.odcs_agent import ODCSAgent

        agent = ODCSAgent()

        # Call tool twice to trigger error
        agent._update_editor_content_tool(content="first", reason="first")
        result = agent._update_editor_content_tool(content="second", reason="second")

        # Verify stop_generation set even on error
        assert result["success"] is False
        assert result["stop_generation"] is True


class TestSessionStateIntegration:
    """Test session state integration for UI updates."""

    def test_tool_updates_session_state_when_available(self):
        """Test that tool updates session_state when available."""
        from backend.agent.odcs_agent import ODCSAgent

        agent = ODCSAgent()

        # Mock session state
        mock_session_state = {}
        agent.session_state = mock_session_state

        test_content = "datacontract:\n  metadata:\n    id: test"
        test_reason = "Test contract"

        # Call tool
        result = agent._update_editor_content_tool(
            content=test_content, reason=test_reason
        )

        # Verify session state updated
        assert "pending_approval" in mock_session_state
        assert mock_session_state["pending_approval"]["new_content"] == test_content
        assert mock_session_state["pending_approval"]["reason"] == test_reason
        assert mock_session_state["needs_rerun"] is True
        assert result["success"] is True

    def test_tool_works_without_session_state(self):
        """Test that tool works when session_state is not available."""
        from backend.agent.odcs_agent import ODCSAgent

        agent = ODCSAgent()
        agent.session_state = None

        # Call tool
        result = agent._update_editor_content_tool(
            content="test content", reason="test reason"
        )

        # Verify tool still works
        assert result["success"] is True
        assert result["stop_generation"] is True
        assert "note" in result
        assert "Session state not available" in result["note"]


class TestToolCallCounterReset:
    """Test that tool call counter resets properly."""

    @pytest.mark.asyncio
    async def test_counter_reset_at_start_of_stream(self):
        """Test that counter is reset at start of process_user_input_stream."""
        from backend.agent.odcs_agent import ODCSAgent

        agent = ODCSAgent()

        # Set counter from previous request
        agent._tool_call_count["_update_editor_content_tool"] = 5

        # Mock stream
        async def mock_stream(*args, **kwargs):
            yield {"type": "complete"}

        # Mock _parse_agent_response to avoid errors
        with (
            patch.object(agent.agent, "stream_async", side_effect=mock_stream),
            patch.object(
                agent,
                "_parse_agent_response",
                return_value=Mock(message="test", suggestions=[], next_steps=[]),
            ),
        ):
            async for event in agent.process_user_input_stream(
                "new request", context={}
            ):
                pass

            # Verify counter was reset
            assert agent._tool_call_count == {}

    @pytest.mark.asyncio
    async def test_counter_allows_one_call_per_request(self):
        """Test that counter allows exactly one call per request."""
        from backend.agent.odcs_agent import ODCSAgent

        agent = ODCSAgent()

        # First request
        result1 = agent._update_editor_content_tool(
            content="content1", reason="reason1"
        )
        assert result1["success"] is True

        # Reset counter (simulating new request)
        agent._tool_call_count = {}

        # Second request should work
        result2 = agent._update_editor_content_tool(
            content="content2", reason="reason2"
        )
        assert result2["success"] is True


class TestToolErrorHandling:
    """Test tool error handling."""

    def test_tool_handles_exception_gracefully(self):
        """Test that tool handles exceptions gracefully."""
        from backend.agent.odcs_agent import ODCSAgent

        agent = ODCSAgent()

        # Mock session_state to raise exception
        mock_session_state = Mock()
        mock_session_state.__setitem__ = Mock(side_effect=Exception("Test error"))
        agent.session_state = mock_session_state

        # Call tool
        result = agent._update_editor_content_tool(
            content="test content", reason="test reason"
        )

        # Verify error handled
        assert result["success"] is False
        assert result["stop_generation"] is True
        assert "error" in result
        assert "Test error" in result["error"]

    def test_tool_logs_error_on_exception(self):
        """Test that tool logs errors when exceptions occur."""
        from backend.agent.odcs_agent import ODCSAgent

        agent = ODCSAgent()

        # Mock session_state to raise exception
        mock_session_state = Mock()
        mock_session_state.__setitem__ = Mock(side_effect=Exception("Test error"))
        agent.session_state = mock_session_state

        # Call tool with logging mock
        with patch("src.odcs_agent.agent.odcs_agent.logger") as mock_logger:
            agent._update_editor_content_tool(content="test", reason="test")

            # Verify error was logged
            mock_logger.error.assert_called()
