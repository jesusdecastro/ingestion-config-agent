"""
Tests for AgentFactory integration with template and RAG systems.

Tests the integration of template knowledge system components with the agent factory.
"""

import tempfile
from pathlib import Path

import pytest

from src.odcs_agent.agent.factory import AgentFactory
from src.odcs_agent.config import Config, StorageConfig


@pytest.fixture
def test_config():
    """Create test configuration with temporary directories."""
    with tempfile.TemporaryDirectory() as temp_dir:
        temp_path = Path(temp_dir)
        
        storage_config = StorageConfig(
            data_dir=temp_path / "data",
            templates_dir=temp_path / "templates", 
            knowledge_base_dir=temp_path / "knowledge_base"
        )
        
        config = Config(storage=storage_config)
        yield config


class TestAgentFactoryIntegration:
    """Test AgentFactory integration with template and RAG systems."""
    
    def test_create_template_system(self, test_config):
        """Test template system creation through factory."""
        template_system = AgentFactory._create_template_system(test_config)
        
        # Should create a template system
        assert template_system is not None
        assert isinstance(template_system, dict)
        
        # Should have all expected components
        expected_components = [
            'manager', 'analyzer', 'template_generator', 
            'doc_generator', 'odcs_doc_generator', 'example_factory', 'storage'
        ]
        
        for component in expected_components:
            assert component in template_system
            assert template_system[component] is not None
    
    def test_create_rag_system(self, test_config):
        """Test RAG system creation through factory."""
        rag_system = AgentFactory._create_rag_system(test_config)
        
        # Should create a RAG system
        assert rag_system is not None
        
        # Should have expected methods/attributes
        assert hasattr(rag_system, 'query_knowledge_base')
        assert hasattr(rag_system, 'knowledge_base')
        assert hasattr(rag_system, 'search_engine')
    
    def test_create_agent_with_template_system(self, test_config):
        """Test agent creation with template system integration."""
        agent = AgentFactory.create_agent_with_fallbacks(
            config=test_config,
            enable_rag=False,
            enable_templates=True
        )
        
        # Should create agent successfully
        assert agent is not None
        
        # Should have template system if creation succeeded
        if agent.template_system is not None:
            assert isinstance(agent.template_system, dict)
            assert 'manager' in agent.template_system
    
    def test_create_agent_with_rag_system(self, test_config):
        """Test agent creation with RAG system integration."""
        agent = AgentFactory.create_agent_with_fallbacks(
            config=test_config,
            enable_rag=True,
            enable_templates=False
        )
        
        # Should create agent successfully
        assert agent is not None
        
        # Should have RAG system if creation succeeded
        if agent.rag_system is not None:
            assert hasattr(agent.rag_system, 'query_knowledge_base')
    
    def test_create_agent_with_both_systems(self, test_config):
        """Test agent creation with both template and RAG systems."""
        agent = AgentFactory.create_agent_with_fallbacks(
            config=test_config,
            enable_rag=True,
            enable_templates=True
        )
        
        # Should create agent successfully
        assert agent is not None
        
        # Should have validator (required)
        assert agent.validator is not None
    
    def test_create_minimal_agent(self):
        """Test minimal agent creation."""
        agent = AgentFactory.create_agent_with_fallbacks(
            enable_rag=False,
            enable_templates=False
        )
        
        # Should create agent successfully
        assert agent is not None
        
        # Should have validator but no optional systems
        assert agent.validator is not None
        # RAG and template systems may be None (fallback behavior)
    
    def test_factory_error_handling(self):
        """Test factory error handling with invalid configuration."""
        # Test with None config (should use default)
        agent = AgentFactory.create_agent_with_fallbacks(config=None)
        assert agent is not None
        
        # Factory should handle errors gracefully and create agent with fallbacks


class TestAgentFactoryComponents:
    """Test individual factory components."""
    
    def test_template_system_components(self, test_config):
        """Test that template system has all required components."""
        template_system = AgentFactory._create_template_system(test_config)
        
        if template_system is not None:
            # Test manager component
            manager = template_system['manager']
            assert hasattr(manager, 'get_templates')
            assert hasattr(manager, 'create_template')
            
            # Test analyzer component
            analyzer = template_system['analyzer']
            assert hasattr(analyzer, 'analyze_model')
            
            # Test generators
            template_generator = template_system['template_generator']
            assert hasattr(template_generator, 'generate_examples')
            
            doc_generator = template_system['doc_generator']
            assert hasattr(doc_generator, 'generate_section_docs')
            
            example_factory = template_system['example_factory']
            assert hasattr(example_factory, 'create_valid_example')
    
    def test_rag_system_components(self, test_config):
        """Test that RAG system has all required components."""
        rag_system = AgentFactory._create_rag_system(test_config)
        
        if rag_system is not None:
            # Test knowledge base
            assert hasattr(rag_system, 'knowledge_base')
            knowledge_base = rag_system.knowledge_base
            assert hasattr(knowledge_base, 'add_document')
            assert hasattr(knowledge_base, 'search_documents')
            
            # Test search engine
            assert hasattr(rag_system, 'search_engine')
            search_engine = rag_system.search_engine
            assert hasattr(search_engine, 'embed_query')
            assert hasattr(search_engine, 'search_similar')


def test_factory_convenience_functions():
    """Test convenience functions for agent creation."""
    from src.odcs_agent.agent.factory import create_odcs_agent, create_minimal_agent
    
    # Test convenience function
    agent = create_odcs_agent()
    assert agent is not None
    
    # Test minimal agent function
    minimal_agent = create_minimal_agent()
    assert minimal_agent is not None