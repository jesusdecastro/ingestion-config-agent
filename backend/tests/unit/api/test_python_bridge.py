"""Unit tests for Python bridge proposal_data handling (Task 1.2)."""

from unittest.mock import AsyncMock, Mock

import pytest
from apps.api.python_bridge import ChatRequest, ChatResponse, ProposalData


class TestProposalDataHandling:
    """Test Task 1.2: Python bridge reads from proposal_data field."""

    @pytest.mark.asyncio
    async def test_reads_proposal_data_from_event(self, mocker):
        """Test that bridge reads from proposal_data field in complete event."""
        # Mock the agent
        mock_agent = Mock()

        # Create mock events with proposal_data
        mock_events = [
            {
                "type": "complete",
                "response": Mock(message="Generated ODCS contract"),
                "proposal_data": {
                    "content": "datacontract:\n  metadata:\n    name: test",
                    "reason": "Generated example ODCS DataContract",
                },
            }
        ]

        # Mock the agent's stream method
        async def mock_stream(*args, **kwargs):
            for event in mock_events:
                yield event

        mock_agent.process_user_input_stream = mock_stream

        # Patch the global agent
        mocker.patch("apps.api.python_bridge.agent", mock_agent)

        # Import after patching
        from apps.api.python_bridge import chat

        # Create request
        request = ChatRequest(
            message="Genera un ODCS de ejemplo", context="", sessionId="test-session"
        )

        # Call the endpoint
        response = await chat(request)

        # Verify proposal was created with correct data
        assert response.proposal is not None
        assert (
            response.proposal.newContent == "datacontract:\n  metadata:\n    name: test"
        )
        assert response.proposal.reason == "Generated example ODCS DataContract"
        assert response.proposal.originalContent == ""

    @pytest.mark.asyncio
    async def test_extracts_content_and_reason_from_proposal_data(self, mocker):
        """Test that content and reason are extracted from proposal_data."""
        mock_agent = Mock()

        test_content = "datacontract:\n  version: 1.0"
        test_reason = "Created initial contract structure"

        mock_events = [
            {
                "type": "complete",
                "response": Mock(message="Done"),
                "proposal_data": {"content": test_content, "reason": test_reason},
            }
        ]

        async def mock_stream(*args, **kwargs):
            for event in mock_events:
                yield event

        mock_agent.process_user_input_stream = mock_stream
        mocker.patch("apps.api.python_bridge.agent", mock_agent)

        from apps.api.python_bridge import chat

        request = ChatRequest(message="test", context="original content")
        response = await chat(request)

        # Verify extraction
        assert response.proposal.newContent == test_content
        assert response.proposal.reason == test_reason
        assert response.proposal.originalContent == "original content"

    @pytest.mark.asyncio
    async def test_handles_missing_proposal_data(self, mocker):
        """Test that bridge handles missing proposal_data gracefully."""
        mock_agent = Mock()

        # Event without proposal_data
        mock_events = [
            {
                "type": "complete",
                "response": Mock(message="Just a response"),
            }
        ]

        async def mock_stream(*args, **kwargs):
            for event in mock_events:
                yield event

        mock_agent.process_user_input_stream = mock_stream
        mocker.patch("apps.api.python_bridge.agent", mock_agent)

        from apps.api.python_bridge import chat

        request = ChatRequest(message="test")
        response = await chat(request)

        # Verify no proposal created
        assert response.proposal is None
        assert response.response == "Just a response"

    @pytest.mark.asyncio
    async def test_handles_incomplete_proposal_data(self, mocker):
        """Test that bridge handles proposal_data with missing fields."""
        mock_agent = Mock()

        # proposal_data with missing reason
        mock_events = [
            {
                "type": "complete",
                "response": Mock(message="Response"),
                "proposal_data": {
                    "content": "some content",
                    # reason is missing
                },
            }
        ]

        async def mock_stream(*args, **kwargs):
            for event in mock_events:
                yield event

        mock_agent.process_user_input_stream = mock_stream
        mocker.patch("apps.api.python_bridge.agent", mock_agent)

        from apps.api.python_bridge import chat

        request = ChatRequest(message="test")
        response = await chat(request)

        # Verify no proposal created when data is incomplete
        assert response.proposal is None

    @pytest.mark.asyncio
    async def test_creates_proposal_data_object_correctly(self, mocker):
        """Test that ProposalData object is created with correct structure."""
        mock_agent = Mock()

        mock_events = [
            {
                "type": "complete",
                "response": Mock(message="Done"),
                "proposal_data": {"content": "new content", "reason": "test reason"},
            }
        ]

        async def mock_stream(*args, **kwargs):
            for event in mock_events:
                yield event

        mock_agent.process_user_input_stream = mock_stream
        mocker.patch("apps.api.python_bridge.agent", mock_agent)

        from apps.api.python_bridge import chat

        request = ChatRequest(message="test", context="old content")
        response = await chat(request)

        # Verify ProposalData structure
        assert isinstance(response.proposal, ProposalData)
        assert hasattr(response.proposal, "newContent")
        assert hasattr(response.proposal, "reason")
        assert hasattr(response.proposal, "originalContent")
        assert response.proposal.newContent == "new content"
        assert response.proposal.reason == "test reason"
        assert response.proposal.originalContent == "old content"

    @pytest.mark.asyncio
    async def test_does_not_read_from_modified_content_field(self, mocker):
        """Test that bridge does NOT read from old modified_content field."""
        mock_agent = Mock()

        # Event with both old and new fields (should only use proposal_data)
        mock_events = [
            {
                "type": "complete",
                "response": Mock(message="Done"),
                "modified_content": "old field content",  # Old field (should be ignored)
                "modification_reason": "old field reason",  # Old field (should be ignored)
                "proposal_data": {
                    "content": "new field content",
                    "reason": "new field reason",
                },
            }
        ]

        async def mock_stream(*args, **kwargs):
            for event in mock_events:
                yield event

        mock_agent.process_user_input_stream = mock_stream
        mocker.patch("apps.api.python_bridge.agent", mock_agent)

        from apps.api.python_bridge import chat

        request = ChatRequest(message="test")
        response = await chat(request)

        # Verify it uses proposal_data, not modified_content
        assert response.proposal.newContent == "new field content"
        assert response.proposal.reason == "new field reason"
