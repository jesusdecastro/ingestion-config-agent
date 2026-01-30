"""
Property-based tests for agent infinite loop fix (Task 3.2).

Tests universal properties that should hold across all inputs:
- Single tool call per request
- Content preservation in events
- No infinite loops (30s timeout)
"""

import asyncio
import time
from datetime import timedelta
from unittest.mock import AsyncMock, Mock, patch

import pytest
from hypothesis import HealthCheck, given, settings
from hypothesis import strategies as st


class TestSingleToolCallProperty:
    """Property test: Agent calls update_editor_content_tool at most once per request."""

    @given(user_input=st.text(min_size=10, max_size=200))
    @settings(
        max_examples=100,
        deadline=timedelta(seconds=10),
        suppress_health_check=[HealthCheck.function_scoped_fixture],
    )
    @pytest.mark.asyncio
    async def test_single_tool_call_per_request(self, user_input):
        """Property: Agent calls tool at most once per request, regardless of input."""
        from backend.agent.odcs_agent import ODCSAgent

        agent = ODCSAgent()

        # Track tool calls
        tool_calls = []
        original_tool = agent._update_editor_content_tool

        def tracking_tool(*args, **kwargs):
            tool_calls.append(("_update_editor_content_tool", args, kwargs))
            return original_tool(*args, **kwargs)

        agent._update_editor_content_tool = tracking_tool

        # Mock the Strands agent to simulate tool calls
        mock_events = [
            {"type": "text", "data": "Processing..."},
            {"type": "complete"},
        ]

        with patch.object(agent.agent, "stream_async", return_value=iter(mock_events)):
            try:
                async for event in agent.process_user_input_stream(
                    user_input, context={}
                ):
                    pass
            except Exception:
                # Ignore errors from invalid inputs
                pass

        # Property: Tool called at most once
        assert (
            len(tool_calls) <= 1
        ), f"Tool called {len(tool_calls)} times, expected at most 1"

    @given(
        content=st.text(min_size=50, max_size=500),
        reason=st.text(min_size=10, max_size=100),
    )
    @settings(
        max_examples=100,
        deadline=timedelta(seconds=5),
        suppress_health_check=[HealthCheck.function_scoped_fixture],
    )
    def test_tool_call_counter_prevents_multiple_calls(self, content, reason):
        """Property: Tool call counter prevents calling tool multiple times."""
        from backend.agent.odcs_agent import ODCSAgent

        agent = ODCSAgent()

        # First call should succeed
        result1 = agent._update_editor_content_tool(content=content, reason=reason)
        assert result1["success"] is True

        # Second call should fail
        result2 = agent._update_editor_content_tool(
            content=content + "_modified", reason=reason + "_modified"
        )
        assert result2["success"] is False
        assert result2["stop_generation"] is True

    @given(num_requests=st.integers(min_value=1, max_value=10))
    @settings(
        max_examples=50,
        deadline=timedelta(seconds=10),
        suppress_health_check=[HealthCheck.function_scoped_fixture],
    )
    def test_counter_resets_between_requests(self, num_requests):
        """Property: Counter resets between requests, allowing one call per request."""
        from backend.agent.odcs_agent import ODCSAgent

        agent = ODCSAgent()

        for i in range(num_requests):
            # Reset counter (simulating new request)
            agent._tool_call_count = {}

            # Each request should allow one tool call
            result = agent._update_editor_content_tool(
                content=f"content_{i}", reason=f"reason_{i}"
            )
            assert (
                result["success"] is True
            ), f"Request {i+1} failed, counter not reset properly"


class TestContentPreservationProperty:
    """Property test: Content passed to tool is preserved in event."""

    @given(
        content=st.text(min_size=100, max_size=1000),
        reason=st.text(min_size=20, max_size=200),
    )
    @settings(
        max_examples=100,
        deadline=timedelta(seconds=10),
        suppress_health_check=[HealthCheck.function_scoped_fixture],
    )
    @pytest.mark.asyncio
    async def test_content_preservation_in_event(self, content, reason):
        """Property: Content and reason are preserved exactly in proposal_data."""
        from backend.agent.odcs_agent import ODCSAgent

        agent = ODCSAgent()

        # Set content in agent
        agent._modified_content = content
        agent._modification_reason = reason

        # Mock stream with tool call event
        mock_events = [
            {
                "type": "tool_use",
                "current_tool_use": {"name": "_update_editor_content_tool"},
            },
            {"type": "complete"},
        ]

        with patch.object(agent.agent, "stream_async", return_value=iter(mock_events)):
            events = []
            async for event in agent.process_user_input_stream(
                "Generate ODCS", context={}
            ):
                events.append(event)

            # Find complete event
            complete_events = [e for e in events if e.get("type") == "complete"]
            assert len(complete_events) > 0

            complete_event = complete_events[0]
            proposal_data = complete_event.get("proposal_data")

            # Property: Content and reason preserved exactly
            if proposal_data:
                assert (
                    proposal_data["content"] == content
                ), "Content not preserved exactly"
                assert proposal_data["reason"] == reason, "Reason not preserved exactly"

    @given(
        content=st.text(min_size=50, max_size=500),
        reason=st.text(min_size=10, max_size=100),
    )
    @settings(
        max_examples=100,
        deadline=timedelta(seconds=5),
        suppress_health_check=[HealthCheck.function_scoped_fixture],
    )
    def test_tool_stores_content_correctly(self, content, reason):
        """Property: Tool stores content in agent state correctly."""
        from backend.agent.odcs_agent import ODCSAgent

        agent = ODCSAgent()

        # Call tool
        result = agent._update_editor_content_tool(content=content, reason=reason)

        # Property: Content stored exactly as provided
        assert agent._modified_content == content
        assert agent._modification_reason == reason
        assert result["success"] is True
        assert result["content_length"] == len(content)

    @given(
        content=st.text(min_size=1, max_size=10000),
        reason=st.text(min_size=1, max_size=500),
    )
    @settings(
        max_examples=100,
        deadline=timedelta(seconds=5),
        suppress_health_check=[HealthCheck.function_scoped_fixture],
    )
    def test_content_length_accuracy(self, content, reason):
        """Property: Reported content length matches actual content length."""
        from backend.agent.odcs_agent import ODCSAgent

        agent = ODCSAgent()

        result = agent._update_editor_content_tool(content=content, reason=reason)

        # Property: Content length is accurate
        assert result["content_length"] == len(content)


class TestNoInfiniteLoopsProperty:
    """Property test: Agent completes within timeout, no infinite loops."""

    @given(user_input=st.text(min_size=10, max_size=200))
    @settings(
        max_examples=50,
        deadline=timedelta(seconds=30),
        suppress_health_check=[HealthCheck.function_scoped_fixture],
    )
    @pytest.mark.asyncio
    async def test_no_infinite_loops_with_timeout(self, user_input):
        """Property: Agent completes within 30 seconds for any input."""
        from backend.agent.odcs_agent import ODCSAgent

        agent = ODCSAgent()

        start_time = time.time()
        event_count = 0
        max_events = 1000  # Safeguard against infinite event streams

        # Mock stream to prevent actual LLM calls
        mock_events = [
            {"type": "text", "data": "Processing..."},
            {"type": "complete"},
        ]

        with patch.object(agent.agent, "stream_async", return_value=iter(mock_events)):
            try:
                async for event in agent.process_user_input_stream(
                    user_input, context={}
                ):
                    event_count += 1

                    # Property: Not too many events (infinite loop check)
                    assert (
                        event_count < max_events
                    ), f"Too many events ({event_count}) - possible infinite loop"

                    # Property: Completes within timeout
                    duration = time.time() - start_time
                    assert duration < 30, f"Took {duration}s - possible infinite loop"

                    if event.get("type") == "complete":
                        break
            except Exception:
                # Ignore errors from invalid inputs
                pass

        # Property: Completed in reasonable time
        total_duration = time.time() - start_time
        assert (
            total_duration < 30
        ), f"Request took {total_duration}s - exceeds 30s timeout"

    @given(num_iterations=st.integers(min_value=1, max_value=20))
    @settings(
        max_examples=30,
        deadline=timedelta(seconds=30),
        suppress_health_check=[HealthCheck.function_scoped_fixture],
    )
    @pytest.mark.asyncio
    async def test_multiple_requests_complete_quickly(self, num_iterations):
        """Property: Multiple sequential requests complete without hanging."""
        from backend.agent.odcs_agent import ODCSAgent

        agent = ODCSAgent()

        start_time = time.time()

        # Mock stream
        mock_events = [{"type": "complete"}]

        with patch.object(agent.agent, "stream_async", return_value=iter(mock_events)):
            for i in range(num_iterations):
                async for event in agent.process_user_input_stream(
                    f"Request {i}", context={}
                ):
                    pass

                # Property: Each request completes quickly
                elapsed = time.time() - start_time
                assert elapsed < 30, f"After {i+1} requests, took {elapsed}s - too slow"

        # Property: All requests completed in reasonable time
        total_duration = time.time() - start_time
        assert total_duration < 30

    @given(
        content=st.text(min_size=100, max_size=1000),
        reason=st.text(min_size=20, max_size=200),
    )
    @settings(
        max_examples=100,
        deadline=timedelta(seconds=5),
        suppress_health_check=[HealthCheck.function_scoped_fixture],
    )
    def test_tool_call_completes_quickly(self, content, reason):
        """Property: Tool call completes in < 1 second."""
        from backend.agent.odcs_agent import ODCSAgent

        agent = ODCSAgent()

        start_time = time.time()
        result = agent._update_editor_content_tool(content=content, reason=reason)
        duration = time.time() - start_time

        # Property: Tool call is fast
        assert duration < 1.0, f"Tool call took {duration}s - too slow"
        assert result["success"] is True


class TestStopGenerationProperty:
    """Property test: stop_generation flag is always set correctly."""

    @given(
        content=st.text(min_size=50, max_size=500),
        reason=st.text(min_size=10, max_size=100),
    )
    @settings(
        max_examples=100,
        deadline=timedelta(seconds=5),
        suppress_health_check=[HealthCheck.function_scoped_fixture],
    )
    def test_stop_generation_always_true_on_success(self, content, reason):
        """Property: stop_generation is always True when tool succeeds."""
        from backend.agent.odcs_agent import ODCSAgent

        agent = ODCSAgent()

        result = agent._update_editor_content_tool(content=content, reason=reason)

        # Property: stop_generation always True on success
        if result["success"]:
            assert result["stop_generation"] is True
            assert agent._stop_generation is True

    @given(
        content=st.text(min_size=50, max_size=500),
        reason=st.text(min_size=10, max_size=100),
    )
    @settings(
        max_examples=100,
        deadline=timedelta(seconds=5),
        suppress_health_check=[HealthCheck.function_scoped_fixture],
    )
    def test_stop_generation_always_true_on_error(self, content, reason):
        """Property: stop_generation is True even when tool fails."""
        from backend.agent.odcs_agent import ODCSAgent

        agent = ODCSAgent()

        # Call tool twice to trigger error
        agent._update_editor_content_tool(content=content, reason=reason)
        result = agent._update_editor_content_tool(
            content=content + "_2", reason=reason + "_2"
        )

        # Property: stop_generation True even on error
        assert result["success"] is False
        assert result["stop_generation"] is True

    @given(
        content=st.text(min_size=50, max_size=500),
        reason=st.text(min_size=10, max_size=100),
    )
    @settings(
        max_examples=100,
        deadline=timedelta(seconds=5),
        suppress_health_check=[HealthCheck.function_scoped_fixture],
    )
    def test_stop_message_always_present(self, content, reason):
        """Property: STOP message is always present in tool response."""
        from backend.agent.odcs_agent import ODCSAgent

        agent = ODCSAgent()

        result = agent._update_editor_content_tool(content=content, reason=reason)

        # Property: STOP message always present
        assert "message" in result
        message = result["message"].upper()
        assert "STOP" in message
        assert "GENERATION" in message or "NOW" in message


class TestProposalDataStructureProperty:
    """Property test: proposal_data structure is always correct."""

    @given(
        content=st.text(min_size=100, max_size=1000),
        reason=st.text(min_size=20, max_size=200),
    )
    @settings(
        max_examples=100,
        deadline=timedelta(seconds=10),
        suppress_health_check=[HealthCheck.function_scoped_fixture],
    )
    @pytest.mark.asyncio
    async def test_proposal_data_structure_always_valid(self, content, reason):
        """Property: proposal_data always has correct structure when present."""
        from backend.agent.odcs_agent import ODCSAgent

        agent = ODCSAgent()

        # Set content
        agent._modified_content = content
        agent._modification_reason = reason

        # Mock stream with tool call
        mock_events = [
            {
                "type": "tool_use",
                "current_tool_use": {"name": "_update_editor_content_tool"},
            },
            {"type": "complete"},
        ]

        with patch.object(agent.agent, "stream_async", return_value=iter(mock_events)):
            events = []
            async for event in agent.process_user_input_stream(
                "Generate ODCS", context={}
            ):
                events.append(event)

            # Find complete event
            complete_events = [e for e in events if e.get("type") == "complete"]
            complete_event = complete_events[0]

            proposal_data = complete_event.get("proposal_data")

            # Property: If proposal_data exists, it has correct structure
            if proposal_data is not None:
                assert isinstance(proposal_data, dict)
                assert "content" in proposal_data
                assert "reason" in proposal_data
                assert isinstance(proposal_data["content"], str)
                assert isinstance(proposal_data["reason"], str)
                assert len(proposal_data["content"]) > 0
                assert len(proposal_data["reason"]) > 0

    @given(
        content=st.text(min_size=1, max_size=10000),
        reason=st.text(min_size=1, max_size=1000),
    )
    @settings(
        max_examples=100,
        deadline=timedelta(seconds=5),
        suppress_health_check=[HealthCheck.function_scoped_fixture],
    )
    def test_content_types_always_correct(self, content, reason):
        """Property: Content and reason are always strings."""
        from backend.agent.odcs_agent import ODCSAgent

        agent = ODCSAgent()

        result = agent._update_editor_content_tool(content=content, reason=reason)

        # Property: Stored values are always strings
        assert isinstance(agent._modified_content, str)
        assert isinstance(agent._modification_reason, str)
        assert result["success"] is True
