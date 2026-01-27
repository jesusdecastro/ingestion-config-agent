"""
Unit tests for ODCS Agent implementation.

Tests the core functionality of the ODCS Agent including initialization,
tool integration, and basic conversation handling.
"""

import pytest
from unittest.mock import Mock, patch
from typing import Dict, Any

from src.odcs_agent.agent import ODCSAgent, create_minimal_agent, AgentFactory
from src.odcs_agent.models import ValidationResult, ValidationError, AgentResponse
from src.odcs_agent.config import Config, Environment


class TestODCSAgent:
    """Test cases for ODCSAgent class."""

    def test_agent_initialization(self):
        """Test that agent can be initialized with minimal configuration."""
        # Create a minimal agent for testing
        agent = create_minimal_agent()
        
        assert agent is not None
        assert hasattr(agent, 'config')
        assert hasattr(agent, 'conversation_history')
        assert hasattr(agent, 'current_section')
        assert hasattr(agent, 'current_datacontract')

    def test_agent_factory_create_minimal(self):
        """Test AgentFactory creates minimal agent successfully."""
        agent = AgentFactory.create_agent_with_fallbacks(
            enable_rag=False,
            enable_templates=False
        )
        
        assert isinstance(agent, ODCSAgent)
        assert agent.rag_system is None
        assert agent.template_system is None

    @patch('src.odcs_agent.agent.odcs_agent.BedrockModel')
    @patch('src.odcs_agent.agent.odcs_agent.Agent')
    def test_agent_initialization_with_mocks(self, mock_agent_class, mock_bedrock_model):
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
        assert hasattr(agent, 'agent')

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
            "contact": "test@example.com"
        }
        
        from src.odcs_agent.models import ODCSSection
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
        
        from src.odcs_agent.models import ODCSSection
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
            "datacontract": {"metadata": {"id": "test"}}
        }
        agent._update_context(context)
        
        # Verify context update
        assert agent.current_section == "metadata"
        assert "metadata" in agent.current_datacontract
        assert agent.current_datacontract["metadata"]["id"] == "test"

    @patch('src.odcs_agent.agent.odcs_agent.ODCSAgent._initialize_agent')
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
        from src.odcs_agent.agent.tools import ODCSTools
        
        tools = ODCSTools()
        
        assert tools is not None
        assert tools.validator is None
        assert tools.rag_system is None
        assert tools.template_system is None

    def test_validate_datacontract_tool_no_validator(self):
        """Test validation tool without validator."""
        from src.odcs_agent.agent.tools import ODCSTools
        
        tools = ODCSTools()
        
        result = tools.validate_datacontract({})
        
        assert isinstance(result, dict)
        assert not result["is_valid"]
        assert "not available" in result["error"]

    def test_search_documentation_fallback(self):
        """Test documentation search with fallback."""
        from src.odcs_agent.agent.tools import ODCSTools
        
        tools = ODCSTools()
        
        results = tools.search_odcs_documentation("metadata fields", "metadata")
        
        assert isinstance(results, list)
        assert len(results) > 0
        assert "content" in results[0]
        assert "metadata" in results[0]["content"].lower()

    def test_load_template_fallback(self):
        """Test template loading with fallback."""
        from src.odcs_agent.agent.tools import ODCSTools
        
        tools = ODCSTools()
        
        template = tools.load_template("basic")
        
        assert isinstance(template, dict)
        assert template["id"] == "basic"
        assert "template_data" in template
        assert "metadata" in template["template_data"]

    def test_suggest_field_values(self):
        """Test field value suggestions."""
        from src.odcs_agent.agent.tools import ODCSTools
        
        tools = ODCSTools()
        
        suggestions = tools.suggest_field_values("metadata", "status")
        
        assert isinstance(suggestions, list)
        assert len(suggestions) > 0
        assert "draft" in suggestions
        assert "active" in suggestions

    def test_analyze_section(self):
        """Test section analysis."""
        from src.odcs_agent.agent.tools import ODCSTools
        
        tools = ODCSTools()
        
        section_data = {
            "api_version": "1.0.0",
            "kind": "DataContract",
            "id": "test",
            "version": "1.0.0",
            "status": "draft",
            "owner": "team",
            "contact": "test@example.com"
        }
        
        analysis = tools.analyze_section(section_data, "metadata")
        
        assert isinstance(analysis, dict)
        assert "completeness_score" in analysis
        assert "recommendations" in analysis
        assert "best_practices" in analysis
        assert analysis["completeness_score"] > 0.5  # Should be reasonably complete

    def test_get_field_help(self):
        """Test field help functionality."""
        from src.odcs_agent.agent.tools import ODCSTools
        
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
            enable_rag=False,
            enable_templates=False
        )
        
        assert isinstance(agent, ODCSAgent)
        assert agent.rag_system is None
        assert agent.template_system is None

    def test_create_default_validator(self):
        """Test default validator creation."""
        validator = AgentFactory._create_default_validator()
        
        assert validator is not None
        # Should return the validator class, not an instance
        from src.odcs_agent.models.validators import DataContractValidator
        assert validator == DataContractValidator

    def test_create_rag_system_placeholder(self):
        """Test RAG system creation (placeholder)."""
        from src.odcs_agent.config import Config
        
        config = Config.from_env()
        rag_system = AgentFactory._create_rag_system(config)
        
        # Should return None as it's a placeholder
        assert rag_system is None

    def test_create_template_system_placeholder(self):
        """Test template system creation (placeholder)."""
        from src.odcs_agent.config import Config
        
        config = Config.from_env()
        template_system = AgentFactory._create_template_system(config)
        
        # Should return None as it's a placeholder
        assert template_system is None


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
    from src.odcs_agent.models import ODCSSection
    valid_data = {
        "api_version": "1.0.0",
        "kind": "DataContract", 
        "id": "test",
        "version": "1.0.0",
        "status": "draft",
        "owner": "team",
        "contact": "test@example.com"
    }
    
    result = agent.validate_section(ODCSSection.METADATA, valid_data)
    assert result.is_valid