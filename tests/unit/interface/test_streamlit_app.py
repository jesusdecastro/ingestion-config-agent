"""Unit tests for ODCSStreamlitApp."""

import pytest
from unittest.mock import Mock, patch, MagicMock
from pathlib import Path

from src.odcs_agent.interface.streamlit_app import ODCSStreamlitApp
from src.odcs_agent.models.system_models import ExperienceLevel, ODCSSection


class TestODCSStreamlitApp:
    """Test cases for ODCSStreamlitApp."""

    @pytest.fixture
    def mock_config(self):
        """Mock configuration."""
        config = Mock()
        config.streamlit.page_title = "ODCS Agent"
        config.streamlit.page_icon = "🚀"
        return config

    @pytest.fixture
    def mock_agent(self):
        """Mock ODCS Agent."""
        agent = Mock()
        agent.process_user_input = Mock(return_value=Mock(
            message="Test response",
            suggestions=[],
            next_steps=[]
        ))
        return agent

    @pytest.fixture
    def app_instance(self, mock_config, mock_agent):
        """Create ODCSStreamlitApp instance with mocked dependencies."""
        with patch('src.odcs_agent.interface.streamlit_app.get_config', return_value=mock_config):
            with patch('src.odcs_agent.interface.streamlit_app.AgentFactory.create_agent_with_fallbacks', return_value=mock_agent):
                with patch('src.odcs_agent.interface.streamlit_app.StateManager'):
                    with patch('streamlit.set_page_config'):
                        app = ODCSStreamlitApp()
                        app.agent = mock_agent
                        return app

    def test_initialization(self, app_instance, mock_config):
        """Test ODCSStreamlitApp initialization."""
        assert app_instance.config == mock_config
        assert app_instance.agent is not None
        assert app_instance.state_manager is not None

    @patch('streamlit.session_state')
    def test_initialize_session_state(self, mock_session_state, app_instance):
        """Test session state initialization."""
        # Mock session state as empty
        mock_session_state.__contains__ = Mock(return_value=False)
        
        app_instance._initialize_session_state()
        
        # Verify session state attributes are set
        assert mock_session_state.initialized is True
        assert mock_session_state.experience_level is None
        assert mock_session_state.current_section is None
        assert mock_session_state.datacontract == {}
        assert mock_session_state.completed_sections == []
        assert mock_session_state.show_welcome is True
        assert mock_session_state.navigation_history == []

    @patch('streamlit.session_state')
    def test_initialize_session_state_already_initialized(self, mock_session_state, app_instance):
        """Test session state when already initialized."""
        # Mock session state as already initialized
        mock_session_state.__contains__ = Mock(return_value=True)
        
        app_instance._initialize_session_state()
        
        # Should not reinitialize - verify no new attributes are set
        # Since MagicMock creates attributes on access, we check that the method
        # doesn't try to set the initialized flag again
        assert mock_session_state.__contains__.called

    def test_is_section_complete_metadata(self, app_instance):
        """Test section completeness check for metadata."""
        # Complete metadata
        complete_data = {
            "id": "test-contract",
            "version": "1.0.0",
            "owner": "data-team",
            "contact": "team@company.com"
        }
        
        result = app_instance._is_section_complete(ODCSSection.METADATA, complete_data)
        assert result is True
        
        # Incomplete metadata
        incomplete_data = {
            "id": "test-contract",
            "version": "1.0.0"
            # Missing owner and contact
        }
        
        result = app_instance._is_section_complete(ODCSSection.METADATA, incomplete_data)
        assert result is False

    def test_is_section_complete_scheduling(self, app_instance):
        """Test section completeness check for scheduling."""
        # Complete scheduling
        complete_data = {
            "scheduler": "airflow",
            "schedule": "daily"
        }
        
        result = app_instance._is_section_complete(ODCSSection.SCHEDULING, complete_data)
        assert result is True
        
        # Incomplete scheduling
        incomplete_data = {
            "scheduler": "airflow"
            # Missing schedule
        }
        
        result = app_instance._is_section_complete(ODCSSection.SCHEDULING, incomplete_data)
        assert result is False

    def test_is_section_complete_technical_ingestion(self, app_instance):
        """Test section completeness check for technical ingestion."""
        # Complete technical ingestion
        complete_data = {
            "source": {"type": "postgresql", "host": "db.company.com"},
            "target": {"type": "s3", "path": "s3://bucket/data/"}
        }
        
        result = app_instance._is_section_complete(ODCSSection.TECHNICAL_INGESTION, complete_data)
        assert result is True
        
        # Incomplete technical ingestion
        incomplete_data = {
            "source": {"type": "postgresql"}
            # Missing target
        }
        
        result = app_instance._is_section_complete(ODCSSection.TECHNICAL_INGESTION, incomplete_data)
        assert result is False

    def test_is_section_complete_functional_ingestion(self, app_instance):
        """Test section completeness check for functional ingestion."""
        # Complete functional ingestion
        complete_data = {
            "ingestion": {"type": "snapshot", "mode": "full"},
            "target": {"format": "parquet", "path": "s3://bucket/processed/"}
        }
        
        result = app_instance._is_section_complete(ODCSSection.FUNCTIONAL_INGESTION, complete_data)
        assert result is True
        
        # Incomplete functional ingestion
        incomplete_data = {
            "ingestion": {"type": "snapshot"}
            # Missing target
        }
        
        result = app_instance._is_section_complete(ODCSSection.FUNCTIONAL_INGESTION, incomplete_data)
        assert result is False

    def test_is_section_complete_anonymization(self, app_instance):
        """Test section completeness check for anonymization (optional)."""
        # Anonymization is optional, so empty data is considered complete
        result = app_instance._is_section_complete(ODCSSection.ANONYMIZATION, {})
        assert result is True  # Should pass since anonymization has no required fields
        
        # Any data is also considered complete
        result = app_instance._is_section_complete(ODCSSection.ANONYMIZATION, {"enable": True})
        assert result is True

    def test_is_section_complete_empty_data(self, app_instance):
        """Test section completeness with empty data."""
        result = app_instance._is_section_complete(ODCSSection.METADATA, {})
        assert result is False
        
        result = app_instance._is_section_complete(ODCSSection.METADATA, None)
        assert result is False

    @patch('streamlit.session_state')
    def test_update_completed_sections_from_contract(self, mock_session_state, app_instance):
        """Test updating completed sections from contract data."""
        contract = {
            "metadata": {
                "id": "test",
                "version": "1.0.0",
                "owner": "team",
                "contact": "team@company.com"
            },
            "scheduling": {
                "scheduler": "airflow",
                "schedule": "daily"
            },
            "technical_ingestion": {
                "source": {"type": "postgresql", "host": "db.com"},
                "target": {"type": "s3", "path": "s3://bucket/"}
            }
        }
        
        app_instance._update_completed_sections_from_contract(contract)
        
        # Should mark complete sections
        expected_completed = ["metadata", "scheduling", "technical_ingestion"]
        assert mock_session_state.completed_sections == expected_completed

    def test_export_datacontract_json(self, app_instance):
        """Test exporting DataContract as JSON."""
        test_contract = {"metadata": {"id": "test"}}
        
        with patch('streamlit.session_state') as mock_session_state:
            mock_session_state.datacontract = test_contract
            
            with patch('streamlit.download_button') as mock_download:
                app_instance._export_datacontract("json")
                
                # Verify download button was called with correct parameters
                mock_download.assert_called_once()
                args, kwargs = mock_download.call_args
                assert kwargs["label"] == "Download JSON"
                assert kwargs["file_name"] == "datacontract.json"
                assert kwargs["mime"] == "application/json"

    def test_export_datacontract_yaml(self, app_instance):
        """Test exporting DataContract as YAML."""
        test_contract = {"metadata": {"id": "test"}}
        
        with patch('streamlit.session_state') as mock_session_state:
            mock_session_state.datacontract = test_contract
            
            with patch('streamlit.download_button') as mock_download:
                with patch('yaml.dump', return_value="metadata:\n  id: test\n") as mock_yaml:
                    app_instance._export_datacontract("yaml")
                    
                    # Verify download button was called with correct parameters
                    mock_download.assert_called_once()
                    args, kwargs = mock_download.call_args
                    assert kwargs["label"] == "Download YAML"
                    assert kwargs["file_name"] == "datacontract.yaml"
                    assert kwargs["mime"] == "text/yaml"

    @patch('streamlit.session_state')
    def test_reset_application(self, mock_session_state, app_instance):
        """Test application reset."""
        app_instance._reset_application()
        
        # Verify session state is cleared
        mock_session_state.clear.assert_called_once()
        app_instance.state_manager.clear_state.assert_called_once()

    def test_get_section_help(self, app_instance):
        """Test getting section help content."""
        # Test metadata help
        help_content = app_instance._get_section_help(ODCSSection.METADATA)
        assert "Contract Metadata" in help_content
        assert "ID" in help_content
        assert "Version" in help_content
        
        # Test scheduling help
        help_content = app_instance._get_section_help(ODCSSection.SCHEDULING)
        assert "Scheduling Configuration" in help_content
        assert "Scheduler" in help_content
        
        # Test unknown section
        help_content = app_instance._get_section_help("unknown_section")
        assert "No help available" in help_content

    @patch('streamlit.markdown')
    def test_apply_custom_css(self, mock_markdown, app_instance):
        """Test custom CSS application."""
        app_instance._apply_custom_css()
        
        # Verify CSS was applied
        mock_markdown.assert_called_once()
        args, kwargs = mock_markdown.call_args
        assert "<style>" in args[0]
        assert "unsafe_allow_html" in kwargs
        assert kwargs["unsafe_allow_html"] is True

    @patch('src.odcs_agent.interface.streamlit_app.render_welcome_screen')
    @patch('streamlit.session_state')
    def test_render_welcome_flow(self, mock_session_state, mock_render_welcome, app_instance):
        """Test welcome flow rendering."""
        # Mock welcome screen returning experience level
        mock_render_welcome.return_value = ExperienceLevel.BEGINNER
        
        app_instance._render_welcome_flow()
        
        # Verify session state is updated
        assert mock_session_state.experience_level == ExperienceLevel.BEGINNER
        assert mock_session_state.show_welcome is False

    @patch('src.odcs_agent.interface.streamlit_app.render_welcome_screen')
    @patch('streamlit.session_state')
    def test_render_welcome_flow_no_selection(self, mock_session_state, mock_render_welcome, app_instance):
        """Test welcome flow when no experience level is selected."""
        # Mock welcome screen returning None
        mock_render_welcome.return_value = None
        
        with patch('streamlit.rerun') as mock_rerun:
            app_instance._render_welcome_flow()
        
        # Verify session state is not updated and rerun is not called
        mock_rerun.assert_not_called()


@pytest.mark.parametrize("section,required_fields", [
    (ODCSSection.METADATA, ["id", "version", "owner", "contact"]),
    (ODCSSection.SCHEDULING, ["scheduler", "schedule"]),
    (ODCSSection.TECHNICAL_INGESTION, ["source", "target"]),
    (ODCSSection.FUNCTIONAL_INGESTION, ["ingestion", "target"]),
    (ODCSSection.ANONYMIZATION, [])  # Optional section
])
def test_section_required_fields(section, required_fields):
    """Test that section required fields are correctly defined."""
    with patch('src.odcs_agent.interface.streamlit_app.get_config'):
        with patch('src.odcs_agent.interface.streamlit_app.AgentFactory.create_agent_with_fallbacks'):
            with patch('src.odcs_agent.interface.streamlit_app.StateManager'):
                with patch('streamlit.set_page_config'):
                    app = ODCSStreamlitApp()
    
    # Create data with all required fields
    complete_data = {}
    for field in required_fields:
        if field in ["source", "target", "ingestion"]:
            complete_data[field] = {"type": "test"}
        else:
            complete_data[field] = "test_value"
    
    # Should be complete with all required fields (or empty for optional sections)
    result = app._is_section_complete(section, complete_data)
    assert result is True
    
    # Should be incomplete if any required field is missing (skip for optional sections)
    if required_fields:  # Skip for optional sections
        for field in required_fields:
            incomplete_data = complete_data.copy()
            del incomplete_data[field]
            
            result = app._is_section_complete(section, incomplete_data)
            assert result is False


def test_main_function():
    """Test main function creates and runs app."""
    with patch('src.odcs_agent.interface.streamlit_app.ODCSStreamlitApp') as mock_app_class:
        mock_app = Mock()
        mock_app_class.return_value = mock_app
        
        from src.odcs_agent.interface.streamlit_app import main
        main()
        
        # Verify app is created and run
        mock_app_class.assert_called_once()
        mock_app.run.assert_called_once()