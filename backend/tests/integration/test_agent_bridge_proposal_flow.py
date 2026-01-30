"""
Integration tests for agent → bridge → UI proposal flow (Task 3.3).

Tests the complete end-to-end flow:
- Agent generates proposal
- Bridge receives and processes it
- UI can accept/reject proposals
"""

import asyncio
from unittest.mock import AsyncMock, Mock, patch

import pytest
import yaml


class TestAgentToBridgeFlow:
    """Test full agent → bridge integration."""

    @pytest.mark.asyncio
    async def test_full_agent_to_bridge_flow(self):
        """Test complete flow from agent to bridge with proposal creation."""
        from apps.api.python_bridge import ChatRequest, chat
        from backend.agent.odcs_agent import ODCSAgent

        # Create agent
        agent = ODCSAgent()

        test_content = "datacontract:\n  metadata:\n    id: test-contract"
        test_reason = "Generated example ODCS contract"

        # Mock the agent's stream to simulate proposal generation
        async def mock_stream(user_input, context):
            # Simulate tool call
            agent._modified_content = test_content
            agent._modification_reason = test_reason

            # Yield tool use event
            yield {
                "type": "tool_use",
                "current_tool_use": {"name": "_update_editor_content_tool"},
            }

            # Yield complete event with proposal_data
            yield {
                "type": "complete",
                "response": Mock(message="Generated ODCS contract"),
                "proposal_data": {"content": test_content, "reason": test_reason},
            }

        # Patch the agent
        with (
            patch("apps.api.python_bridge.agent") as mock_agent,
            patch.object(agent, "process_user_input_stream", side_effect=mock_stream),
        ):
            mock_agent.process_user_input_stream = mock_stream

            # Create request
            request = ChatRequest(
                message="Genera un ODCS de ejemplo",
                context="",
                sessionId="test-session",
            )

            # Call bridge endpoint
            response = await chat(request)

            # Verify proposal created
            assert response.proposal is not None
            assert response.proposal.newContent == test_content
            assert response.proposal.reason == test_reason
            assert response.proposal.originalContent == ""

    @pytest.mark.asyncio
    async def test_bridge_handles_no_proposal(self):
        """Test bridge handles requests without proposals correctly."""
        from apps.api.python_bridge import ChatRequest, chat

        # Mock agent stream without proposal
        async def mock_stream(user_input, context):
            yield {"type": "text", "data": "Just a response"}
            yield {
                "type": "complete",
                "response": Mock(message="Here's some information"),
                "proposal_data": None,
            }

        with patch("apps.api.python_bridge.agent") as mock_agent:
            mock_agent.process_user_input_stream = mock_stream

            request = ChatRequest(message="What is ODCS?")
            response = await chat(request)

            # Verify no proposal created
            assert response.proposal is None
            assert response.response == "Here's some information"

    @pytest.mark.asyncio
    async def test_bridge_handles_incomplete_proposal_data(self):
        """Test bridge handles incomplete proposal_data gracefully."""
        from apps.api.python_bridge import ChatRequest, chat

        # Mock agent stream with incomplete proposal_data
        async def mock_stream(user_input, context):
            yield {
                "type": "complete",
                "response": Mock(message="Response"),
                "proposal_data": {
                    "content": "some content",
                    # reason is missing
                },
            }

        with patch("apps.api.python_bridge.agent") as mock_agent:
            mock_agent.process_user_input_stream = mock_stream

            request = ChatRequest(message="test")
            response = await chat(request)

            # Verify no proposal created when data incomplete
            assert response.proposal is None

    @pytest.mark.asyncio
    async def test_bridge_preserves_original_content(self):
        """Test bridge preserves original content in proposal."""
        from apps.api.python_bridge import ChatRequest, chat

        original_content = "datacontract:\n  metadata:\n    id: original"
        new_content = "datacontract:\n  metadata:\n    id: modified"

        async def mock_stream(user_input, context):
            yield {
                "type": "complete",
                "response": Mock(message="Modified contract"),
                "proposal_data": {
                    "content": new_content,
                    "reason": "Updated contract ID",
                },
            }

        with patch("apps.api.python_bridge.agent") as mock_agent:
            mock_agent.process_user_input_stream = mock_stream

            request = ChatRequest(message="Change the ID", context=original_content)
            response = await chat(request)

            # Verify original content preserved
            assert response.proposal is not None
            assert response.proposal.originalContent == original_content
            assert response.proposal.newContent == new_content


class TestProposalCreationWithRealAgent:
    """Test proposal creation with real agent instance."""

    @pytest.mark.asyncio
    async def test_agent_generates_proposal_correctly(self):
        """Test that agent generates proposal with correct structure."""
        from backend.agent.odcs_agent import ODCSAgent

        agent = ODCSAgent()

        test_content = "datacontract:\n  metadata:\n    id: test"
        test_reason = "Test contract generation"

        # Set content in agent
        agent._modified_content = test_content
        agent._modification_reason = test_reason

        # Mock stream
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

            # Verify proposal_data structure
            assert "proposal_data" in complete_event
            proposal_data = complete_event["proposal_data"]
            assert proposal_data is not None
            assert proposal_data["content"] == test_content
            assert proposal_data["reason"] == test_reason

    @pytest.mark.asyncio
    async def test_agent_tool_call_creates_proposal_data(self):
        """Test that calling the tool creates proposal_data in event."""
        from backend.agent.odcs_agent import ODCSAgent

        agent = ODCSAgent()

        # Call tool directly
        result = agent._update_editor_content_tool(
            content="test content", reason="test reason"
        )

        # Verify tool succeeded
        assert result["success"] is True
        assert result["stop_generation"] is True

        # Verify content stored
        assert agent._modified_content == "test content"
        assert agent._modification_reason == "test reason"

    @pytest.mark.asyncio
    async def test_agent_resets_content_after_stream(self):
        """Test that agent resets content after streaming completes."""
        from backend.agent.odcs_agent import ODCSAgent

        agent = ODCSAgent()

        # Set initial content
        agent._modified_content = "test content"
        agent._modification_reason = "test reason"

        # Mock stream
        mock_events = [{"type": "complete"}]

        with patch.object(agent.agent, "stream_async", return_value=iter(mock_events)):
            async for event in agent.process_user_input_stream("test", context={}):
                pass

            # Verify content reset
            assert agent._modified_content is None
            assert agent._modification_reason is None


class TestAcceptButtonFunctionality:
    """Test Accept button functionality (UI integration)."""

    @pytest.mark.asyncio
    async def test_accept_applies_new_content(self):
        """Test that accepting proposal applies new content."""
        from apps.api.python_bridge import ChatRequest, chat

        original_content = "datacontract:\n  metadata:\n    id: old"
        new_content = "datacontract:\n  metadata:\n    id: new"

        async def mock_stream(user_input, context):
            yield {
                "type": "complete",
                "response": Mock(message="Updated"),
                "proposal_data": {
                    "content": new_content,
                    "reason": "Updated ID",
                },
            }

        with patch("apps.api.python_bridge.agent") as mock_agent:
            mock_agent.process_user_input_stream = mock_stream

            request = ChatRequest(message="Update ID", context=original_content)
            response = await chat(request)

            # Verify proposal contains new content
            assert response.proposal is not None
            assert response.proposal.newContent == new_content

            # In real UI, Accept button would apply newContent to editor
            # Here we verify the data is correct for that operation
            applied_content = response.proposal.newContent
            assert applied_content == new_content
            assert "id: new" in applied_content

    @pytest.mark.asyncio
    async def test_accept_preserves_valid_yaml(self):
        """Test that accepted content is valid YAML."""
        from apps.api.python_bridge import ChatRequest, chat

        new_content = """datacontract:
  metadata:
    id: test-contract
    version: 1.0.0
    owner: data-team
"""

        async def mock_stream(user_input, context):
            yield {
                "type": "complete",
                "response": Mock(message="Generated"),
                "proposal_data": {
                    "content": new_content,
                    "reason": "Generated contract",
                },
            }

        with patch("apps.api.python_bridge.agent") as mock_agent:
            mock_agent.process_user_input_stream = mock_stream

            request = ChatRequest(message="Generate ODCS")
            response = await chat(request)

            # Verify content is valid YAML
            assert response.proposal is not None
            parsed = yaml.safe_load(response.proposal.newContent)
            assert parsed is not None
            assert "datacontract" in parsed
            assert "metadata" in parsed["datacontract"]


class TestRejectButtonFunctionality:
    """Test Reject button functionality (UI integration)."""

    @pytest.mark.asyncio
    async def test_reject_keeps_original_content(self):
        """Test that rejecting proposal keeps original content."""
        from apps.api.python_bridge import ChatRequest, chat

        original_content = "datacontract:\n  metadata:\n    id: original"
        new_content = "datacontract:\n  metadata:\n    id: modified"

        async def mock_stream(user_input, context):
            yield {
                "type": "complete",
                "response": Mock(message="Modified"),
                "proposal_data": {
                    "content": new_content,
                    "reason": "Modified ID",
                },
            }

        with patch("apps.api.python_bridge.agent") as mock_agent:
            mock_agent.process_user_input_stream = mock_stream

            request = ChatRequest(message="Modify", context=original_content)
            response = await chat(request)

            # Verify original content available
            assert response.proposal is not None
            assert response.proposal.originalContent == original_content

            # In real UI, Reject button would keep originalContent
            # Here we verify the data is correct for that operation
            kept_content = response.proposal.originalContent
            assert kept_content == original_content
            assert "id: original" in kept_content

    @pytest.mark.asyncio
    async def test_reject_discards_new_content(self):
        """Test that rejecting proposal discards new content."""
        from apps.api.python_bridge import ChatRequest, chat

        original_content = "datacontract:\n  metadata:\n    id: keep-this"
        new_content = "datacontract:\n  metadata:\n    id: discard-this"

        async def mock_stream(user_input, context):
            yield {
                "type": "complete",
                "response": Mock(message="Modified"),
                "proposal_data": {
                    "content": new_content,
                    "reason": "Modified",
                },
            }

        with patch("apps.api.python_bridge.agent") as mock_agent:
            mock_agent.process_user_input_stream = mock_stream

            request = ChatRequest(message="Modify", context=original_content)
            response = await chat(request)

            # Verify both contents available for UI decision
            assert response.proposal is not None
            assert response.proposal.originalContent == original_content
            assert response.proposal.newContent == new_content

            # Simulate reject: use original content
            final_content = response.proposal.originalContent
            assert "keep-this" in final_content
            assert "discard-this" not in final_content


class TestEndToEndProposalFlow:
    """Test complete end-to-end proposal flow."""

    @pytest.mark.asyncio
    async def test_complete_proposal_workflow(self):
        """Test complete workflow: generate → propose → accept/reject."""
        from apps.api.python_bridge import ChatRequest, chat

        # Step 1: User requests ODCS generation
        user_message = "Genera un ODCS de ejemplo"
        original_content = ""

        generated_content = """datacontract:
  metadata:
    id: example-contract
    version: 1.0.0
    owner: data-team
    contact: data@example.com
"""

        async def mock_stream(user_input, context):
            yield {
                "type": "complete",
                "response": Mock(message="Generated ODCS contract"),
                "proposal_data": {
                    "content": generated_content,
                    "reason": "Generated example ODCS DataContract",
                },
            }

        with patch("apps.api.python_bridge.agent") as mock_agent:
            mock_agent.process_user_input_stream = mock_stream

            # Step 2: Bridge processes request
            request = ChatRequest(
                message=user_message,
                context=original_content,
                sessionId="test-session",
            )
            response = await chat(request)

            # Step 3: Verify proposal created
            assert response.proposal is not None
            assert response.proposal.newContent == generated_content
            assert response.proposal.reason == "Generated example ODCS DataContract"
            assert response.proposal.originalContent == original_content

            # Step 4: Simulate Accept - apply new content
            accepted_content = response.proposal.newContent
            assert "example-contract" in accepted_content

            # Step 5: Verify accepted content is valid
            parsed = yaml.safe_load(accepted_content)
            assert parsed["datacontract"]["metadata"]["id"] == "example-contract"

    @pytest.mark.asyncio
    async def test_multiple_proposal_cycles(self):
        """Test multiple proposal cycles in sequence."""
        from apps.api.python_bridge import ChatRequest, chat

        # Cycle 1: Generate initial contract
        content_v1 = "datacontract:\n  metadata:\n    id: v1"

        async def mock_stream_v1(user_input, context):
            yield {
                "type": "complete",
                "response": Mock(message="Generated v1"),
                "proposal_data": {
                    "content": content_v1,
                    "reason": "Initial generation",
                },
            }

        with patch("apps.api.python_bridge.agent") as mock_agent:
            mock_agent.process_user_input_stream = mock_stream_v1

            request1 = ChatRequest(message="Generate ODCS")
            response1 = await chat(request1)

            assert response1.proposal is not None
            assert response1.proposal.newContent == content_v1

        # Cycle 2: Modify contract
        content_v2 = "datacontract:\n  metadata:\n    id: v2"

        async def mock_stream_v2(user_input, context):
            yield {
                "type": "complete",
                "response": Mock(message="Modified to v2"),
                "proposal_data": {
                    "content": content_v2,
                    "reason": "Updated version",
                },
            }

        with patch("apps.api.python_bridge.agent") as mock_agent:
            mock_agent.process_user_input_stream = mock_stream_v2

            request2 = ChatRequest(message="Update", context=content_v1)
            response2 = await chat(request2)

            assert response2.proposal is not None
            assert response2.proposal.newContent == content_v2
            assert response2.proposal.originalContent == content_v1

    @pytest.mark.asyncio
    async def test_error_handling_in_proposal_flow(self):
        """Test error handling in proposal flow."""
        from apps.api.python_bridge import ChatRequest, chat
        from fastapi import HTTPException

        # Mock agent error
        async def mock_stream_error(user_input, context):
            yield {"type": "error", "error": "Test error"}

        with patch("apps.api.python_bridge.agent") as mock_agent:
            mock_agent.process_user_input_stream = mock_stream_error

            request = ChatRequest(message="Generate ODCS")

            # Verify error handled
            with pytest.raises(HTTPException) as exc_info:
                await chat(request)

            assert exc_info.value.status_code == 500
