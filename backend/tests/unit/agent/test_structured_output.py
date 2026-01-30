"""Tests for structured output contract generation."""

import pytest

from backend.agent.odcs_agent import ODCSAgent
from backend.models.agent_models import ODCSProposal


def test_odcs_proposal_model():
    """Test ODCSProposal model creation."""
    proposal = ODCSProposal(
        content="metadata:\n  id: test",
        reason="Test contract",
        format="yaml",
        validation_passed=True,
    )

    assert proposal.content == "metadata:\n  id: test"
    assert proposal.reason == "Test contract"
    assert proposal.format == "yaml"
    assert proposal.validation_passed is True


@pytest.mark.skip(reason="Requires AWS credentials and Bedrock access")
def test_generate_contract_structured():
    """Test contract generation with structured output."""
    agent = ODCSAgent()

    result = agent.generate_contract_structured(
        "Create a customer data pipeline contract", context={}
    )

    assert isinstance(result, ODCSProposal)
    assert result.content
    assert result.reason
    assert "metadata" in result.content.lower()


@pytest.mark.skip(reason="Requires AWS credentials and Bedrock access")
def test_no_infinite_loop():
    """Test that generation doesn't loop infinitely."""
    import time

    agent = ODCSAgent()

    start = time.time()
    result = agent.generate_contract_structured("Create a simple contract", context={})
    duration = time.time() - start

    # Should complete in < 30 seconds
    assert duration < 30, f"Generation took {duration}s - possible infinite loop"
    assert result.content
