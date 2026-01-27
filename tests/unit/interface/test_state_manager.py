"""Unit tests for StateManager."""

import json
import pytest
from pathlib import Path
from unittest.mock import Mock, patch, mock_open
from datetime import datetime

from src.odcs_agent.interface.state_manager import StateManager
from src.odcs_agent.models.system_models import ExperienceLevel


class TestStateManager:
    """Test cases for StateManager."""

    @pytest.fixture
    def mock_config(self):
        """Mock configuration."""
        config = Mock()
        config.data_dir = Path("/tmp/test_data")
        config.enable_encryption = False
        return config

    @pytest.fixture
    def state_manager(self, mock_config):
        """Create StateManager instance with mocked config."""
        with patch('src.odcs_agent.interface.state_manager.get_config', return_value=mock_config):
            return StateManager()

    @pytest.fixture
    def sample_state_data(self):
        """Sample state data for testing."""
        return {
            "timestamp": "2024-01-01T12:00:00",
            "experience_level": "beginner",
            "current_section": "metadata",
            "datacontract": {"metadata": {"id": "test-contract"}},
            "completed_sections": ["metadata"],
            "show_welcome": False,
            "navigation_history": ["metadata"],
            "validation_cache": {},
            "user_preferences": {}
        }

    def test_initialization(self, state_manager):
        """Test StateManager initialization."""
        assert state_manager.auto_save_enabled is True
        assert state_manager.encryption_enabled is False
        assert state_manager._cipher_suite is None

    def test_initialization_with_encryption(self, mock_config):
        """Test StateManager initialization with encryption enabled."""
        mock_config.enable_encryption = True
        
        with patch('src.odcs_agent.interface.state_manager.get_config', return_value=mock_config):
            with patch.dict('os.environ', {'ODCS_ENCRYPTION_KEY': 'test-key'}):
                state_manager = StateManager()
                assert state_manager.encryption_enabled is True

    @patch('streamlit.session_state')
    def test_save_state_success(self, mock_session_state, state_manager, sample_state_data):
        """Test successful state saving."""
        # Mock session state attributes
        for key, value in sample_state_data.items():
            setattr(mock_session_state, key, value)

        with patch('builtins.open', mock_open()) as mock_file:
            with patch.object(Path, 'mkdir'):
                result = state_manager.save_state()

        assert result is True
        mock_file.assert_called_once()

    @patch('streamlit.session_state')
    def test_save_state_failure(self, mock_session_state, state_manager):
        """Test state saving failure."""
        with patch('builtins.open', side_effect=IOError("Permission denied")):
            with patch.object(Path, 'mkdir'):
                result = state_manager.save_state()

        assert result is False

    def test_load_state_success(self, state_manager, sample_state_data):
        """Test successful state loading."""
        json_data = json.dumps(sample_state_data)
        
        with patch('builtins.open', mock_open(read_data=json_data)):
            with patch.object(Path, 'exists', return_value=True):
                with patch('streamlit.session_state') as mock_session_state:
                    result = state_manager.load_state()

        assert result is True

    def test_load_state_no_file(self, state_manager):
        """Test loading state when no file exists."""
        with patch.object(Path, 'exists', return_value=False):
            result = state_manager.load_state()

        assert result is False

    def test_load_state_invalid_json(self, state_manager):
        """Test loading state with invalid JSON."""
        with patch('builtins.open', mock_open(read_data="invalid json")):
            with patch.object(Path, 'exists', return_value=True):
                result = state_manager.load_state()

        assert result is False

    def test_clear_state(self, state_manager):
        """Test clearing state."""
        with patch.object(Path, 'exists', return_value=True):
            with patch.object(Path, 'unlink') as mock_unlink:
                with patch('streamlit.session_state') as mock_session_state:
                    # Mock session state keys
                    mock_session_state.__contains__ = Mock(return_value=True)
                    mock_session_state.__delitem__ = Mock()
                    
                    result = state_manager.clear_state()

        assert result is True
        mock_unlink.assert_called_once()

    def test_export_datacontract_json(self, state_manager):
        """Test exporting DataContract as JSON."""
        test_contract = {"metadata": {"id": "test"}}
        
        with patch('streamlit.session_state') as mock_session_state:
            mock_session_state.datacontract = test_contract
            
            result = state_manager.export_datacontract("json")

        assert result is not None
        assert "test" in result
        # Verify it's valid JSON
        parsed = json.loads(result)
        assert parsed == test_contract

    def test_export_datacontract_yaml(self, state_manager):
        """Test exporting DataContract as YAML."""
        test_contract = {"metadata": {"id": "test"}}
        
        with patch('streamlit.session_state') as mock_session_state:
            mock_session_state.datacontract = test_contract
            
            with patch('yaml.dump', return_value="metadata:\n  id: test\n") as mock_yaml:
                result = state_manager.export_datacontract("yaml")

        assert result is not None
        assert "metadata:" in result
        mock_yaml.assert_called_once()

    def test_export_datacontract_empty(self, state_manager):
        """Test exporting empty DataContract."""
        with patch('streamlit.session_state') as mock_session_state:
            mock_session_state.datacontract = {}
            
            result = state_manager.export_datacontract("json")

        assert result is None

    def test_import_datacontract_json(self, state_manager):
        """Test importing DataContract from JSON."""
        test_contract = {"metadata": {"id": "imported"}}
        json_content = json.dumps(test_contract)
        
        with patch('streamlit.session_state') as mock_session_state:
            result = state_manager.import_datacontract(json_content, "json")

        assert result is True
        assert mock_session_state.datacontract == test_contract

    def test_import_datacontract_yaml(self, state_manager):
        """Test importing DataContract from YAML."""
        test_contract = {"metadata": {"id": "imported"}}
        yaml_content = "metadata:\n  id: imported"
        
        with patch('yaml.safe_load', return_value=test_contract) as mock_yaml:
            with patch('streamlit.session_state') as mock_session_state:
                result = state_manager.import_datacontract(yaml_content, "yaml")

        assert result is True
        assert mock_session_state.datacontract == test_contract
        mock_yaml.assert_called_once()

    def test_import_datacontract_invalid_json(self, state_manager):
        """Test importing invalid JSON."""
        with patch('streamlit.session_state'):
            result = state_manager.import_datacontract("invalid json", "json")

        assert result is False

    def test_get_state_info(self, state_manager):
        """Test getting state information."""
        with patch.object(Path, 'exists', return_value=True):
            with patch.object(Path, 'stat') as mock_stat:
                mock_stat.return_value.st_mtime = 1640995200  # 2022-01-01
                with patch('streamlit.session_state') as mock_session_state:
                    mock_session_state.completed_sections = ["metadata"]
                    mock_session_state.datacontract = {"test": "data"}
                    
                    info = state_manager.get_state_info()

        assert info["state_file_exists"] is True
        assert info["current_sections"] == 1
        assert info["has_datacontract"] is True

    def test_backup_state(self, state_manager, sample_state_data):
        """Test creating state backup."""
        with patch('streamlit.session_state') as mock_session_state:
            for key, value in sample_state_data.items():
                setattr(mock_session_state, key, value)
            
            with patch('builtins.open', mock_open()) as mock_file:
                result = state_manager.backup_state("test_backup")

        assert result is True
        mock_file.assert_called_once()

    def test_list_backups(self, state_manager, sample_state_data):
        """Test listing available backups."""
        backup_file = Path("/tmp/test_data/state_backup_test.json")
        
        with patch.object(Path, 'glob', return_value=[backup_file]):
            with patch('builtins.open', mock_open(read_data=json.dumps(sample_state_data))):
                backups = state_manager.list_backups()

        assert len(backups) == 1
        assert backups[0]["name"] == sample_state_data.get("backup_name", "Unknown")

    def test_restore_backup(self, state_manager, sample_state_data):
        """Test restoring from backup."""
        backup_data = sample_state_data.copy()
        backup_data["backup_name"] = "test_backup"
        
        with patch.object(Path, 'exists', return_value=True):
            with patch('builtins.open', mock_open(read_data=json.dumps(backup_data))):
                with patch('streamlit.session_state') as mock_session_state:
                    with patch.object(state_manager, 'save_state', return_value=True):
                        result = state_manager.restore_backup("test_backup.json")

        assert result is True


@pytest.mark.parametrize("experience_level", [
    ExperienceLevel.BEGINNER,
    ExperienceLevel.INTERMEDIATE,
    ExperienceLevel.ADVANCED
])
def test_experience_level_validation(experience_level):
    """Test experience level validation in state restoration."""
    state_manager = StateManager()
    state_data = {"experience_level": experience_level.value}
    
    with patch('streamlit.session_state') as mock_session_state:
        state_manager._restore_session_state(state_data)
        
    assert mock_session_state.experience_level == experience_level


def test_encryption_key_derivation():
    """Test encryption key derivation."""
    with patch.dict('os.environ', {'ODCS_ENCRYPTION_KEY': 'test-key-material'}):
        mock_config = Mock()
        mock_config.data_dir = Path("/tmp/test")
        mock_config.enable_encryption = True
        
        with patch('src.odcs_agent.interface.state_manager.get_config', return_value=mock_config):
            state_manager = StateManager()
            
        assert state_manager.encryption_enabled is True
        assert state_manager._cipher_suite is not None