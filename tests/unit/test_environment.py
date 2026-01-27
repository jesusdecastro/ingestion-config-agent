"""Unit tests for environment validation functionality."""

import sys
import pytest
from unittest.mock import Mock, patch, MagicMock
from pathlib import Path

from odcs_agent.environment import (
    EnvironmentValidator,
    ValidationResult,
    ValidationStatus,
    validate_environment
)


class TestEnvironmentValidator:
    """Test cases for EnvironmentValidator class."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.validator = EnvironmentValidator()
    
    def test_validate_python_version_success(self):
        """Test Python version validation with valid version."""
        # Current Python should be >= 3.11 for this project
        result = self.validator.validate_python_version()
        
        # Should pass since we're running on Python 3.11+
        assert result.status == ValidationStatus.VALID
        assert "meets requirement" in result.message
    
    @patch('sys.version_info', (3, 10))
    def test_validate_python_version_failure(self):
        """Test Python version validation with invalid version."""
        result = self.validator.validate_python_version()
        
        assert result.status == ValidationStatus.ERROR
        assert "below minimum requirement" in result.message
        assert result.fix_suggestion is not None
        assert "Python 3.11+" in result.fix_suggestion
    
    def test_validate_virtual_environment_active(self):
        """Test virtual environment validation when venv is active."""
        # Mock virtual environment detection
        with patch('sys.prefix', '/path/to/venv'), \
             patch('sys.base_prefix', '/path/to/system/python'):
            
            result = self.validator.validate_virtual_environment()
            
            assert result.status == ValidationStatus.VALID
            assert "Virtual environment is active" in result.message
    
    def test_validate_virtual_environment_inactive(self):
        """Test virtual environment validation when no venv is active."""
        # Mock system Python (no virtual environment)
        with patch('sys.prefix', '/usr/bin/python'), \
             patch('sys.base_prefix', '/usr/bin/python'), \
             patch('hasattr', return_value=False):
            
            result = self.validator.validate_virtual_environment()
            
            assert result.status == ValidationStatus.WARNING
            assert "No virtual environment detected" in result.message
            assert result.fix_suggestion is not None
    
    @patch('importlib.util.find_spec')
    @patch('importlib.import_module')
    def test_validate_package_installation_success(self, mock_import, mock_find_spec):
        """Test successful package validation."""
        # Mock successful package import
        mock_find_spec.return_value = Mock()
        mock_module = Mock()
        mock_module.__version__ = "1.0.0"
        mock_import.return_value = mock_module
        
        result = self.validator.validate_package_installation("test_package")
        
        assert result.status == ValidationStatus.VALID
        assert "is available" in result.message
        assert "Version: 1.0.0" in result.details
    
    @patch('importlib.util.find_spec')
    def test_validate_package_installation_not_found(self, mock_find_spec):
        """Test package validation when package is not found."""
        mock_find_spec.return_value = None
        
        result = self.validator.validate_package_installation("missing_package")
        
        assert result.status == ValidationStatus.ERROR
        assert "not found" in result.message
        assert result.fix_suggestion is not None
    
    @patch('importlib.util.find_spec')
    def test_validate_package_installation_optional_not_found(self, mock_find_spec):
        """Test optional package validation when package is not found."""
        mock_find_spec.return_value = None
        
        result = self.validator.validate_package_installation("optional_package", required=False)
        
        assert result.status == ValidationStatus.WARNING
        assert "not found" in result.message
    
    @patch('importlib.util.find_spec')
    @patch('importlib.import_module')
    def test_validate_package_installation_import_error(self, mock_import, mock_find_spec):
        """Test package validation when import fails."""
        mock_find_spec.return_value = Mock()
        mock_import.side_effect = ImportError("Import failed")
        
        result = self.validator.validate_package_installation("broken_package")
        
        assert result.status == ValidationStatus.ERROR
        assert "import failed" in result.message
        assert "Import failed" in result.details
    
    @patch('importlib.import_module')
    def test_validate_strands_agent_sdk_success(self, mock_import):
        """Test successful Strands Agent SDK validation."""
        # Mock successful imports
        mock_strands = Mock()
        mock_strands.__version__ = "0.1.0"
        mock_bedrock = Mock()
        
        def side_effect(module_name):
            if module_name == "strands_agents":
                return mock_strands
            elif module_name == "strands_agents.providers":
                mock_providers = Mock()
                mock_providers.BedrockProvider = mock_bedrock
                return mock_providers
            return Mock()
        
        mock_import.side_effect = side_effect
        
        result = self.validator.validate_strands_agent_sdk()
        
        assert result.status == ValidationStatus.VALID
        assert "Bedrock provider is available" in result.message
    
    @patch('importlib.import_module')
    def test_validate_strands_agent_sdk_no_bedrock(self, mock_import):
        """Test Strands Agent SDK validation when Bedrock provider is missing."""
        def side_effect(module_name):
            if module_name == "strands_agents":
                return Mock()
            elif module_name == "strands_agents.providers":
                raise ImportError("No module named 'strands_agents.providers'")
            return Mock()
        
        mock_import.side_effect = side_effect
        
        result = self.validator.validate_strands_agent_sdk()
        
        assert result.status == ValidationStatus.ERROR
        assert "Bedrock provider not available" in result.message
    
    @patch('importlib.import_module')
    def test_validate_strands_agent_sdk_not_installed(self, mock_import):
        """Test Strands Agent SDK validation when not installed."""
        mock_import.side_effect = ImportError("No module named 'strands_agents'")
        
        result = self.validator.validate_strands_agent_sdk()
        
        assert result.status == ValidationStatus.ERROR
        assert "not found" in result.message
    
    @patch('boto3.Session')
    def test_validate_aws_credentials_success(self, mock_session):
        """Test successful AWS credentials validation."""
        # Mock successful credential validation
        mock_session_instance = Mock()
        mock_credentials = Mock()
        mock_credentials.access_key = "AKIAIOSFODNN7EXAMPLE"
        mock_session_instance.get_credentials.return_value = mock_credentials
        mock_session_instance.client.return_value = Mock()
        mock_session.return_value = mock_session_instance
        
        result = self.validator.validate_aws_credentials()
        
        assert result.status == ValidationStatus.VALID
        assert "credentials are configured" in result.message
    
    @patch('boto3.Session')
    def test_validate_aws_credentials_no_credentials(self, mock_session):
        """Test AWS credentials validation when no credentials found."""
        mock_session_instance = Mock()
        mock_session_instance.get_credentials.return_value = None
        mock_session.return_value = mock_session_instance
        
        result = self.validator.validate_aws_credentials()
        
        assert result.status == ValidationStatus.WARNING
        assert "No AWS credentials found" in result.message
    
    @patch('boto3.Session')
    def test_validate_aws_credentials_import_error(self, mock_session):
        """Test AWS credentials validation when boto3 not available."""
        with patch('importlib.import_module', side_effect=ImportError("No module named 'boto3'")):
            result = self.validator.validate_aws_credentials()
            
            assert result.status == ValidationStatus.ERROR
            assert "boto3 not available" in result.message
    
    @patch('pathlib.Path.cwd')
    def test_validate_project_structure_success(self, mock_cwd):
        """Test successful project structure validation."""
        # Mock project root with all required directories
        mock_root = Mock()
        mock_cwd.return_value = mock_root
        
        # Mock all required directories as existing
        def mock_exists_side_effect():
            return True
        
        mock_path = Mock()
        mock_path.exists = mock_exists_side_effect
        mock_root.__truediv__ = Mock(return_value=mock_path)
        
        result = self.validator.validate_project_structure()
        
        assert result.status == ValidationStatus.VALID
        assert "structure is valid" in result.message
    
    @patch('pathlib.Path.cwd')
    def test_validate_project_structure_missing_dirs(self, mock_cwd):
        """Test project structure validation with missing directories."""
        mock_root = Mock()
        mock_cwd.return_value = mock_root
        
        # Mock some directories as missing
        def mock_truediv(path_str):
            mock_path = Mock()
            # Make some directories missing
            mock_path.exists.return_value = "tests" not in str(path_str)
            return mock_path
        
        mock_root.__truediv__ = mock_truediv
        
        result = self.validator.validate_project_structure()
        
        assert result.status == ValidationStatus.WARNING
        assert "directories are missing" in result.message
    
    def test_run_full_validation(self):
        """Test running full validation suite."""
        results = self.validator.run_full_validation()
        
        # Should have results for all validation checks
        assert len(results) > 0
        assert all(isinstance(result, ValidationResult) for result in results)
    
    def test_get_validation_summary(self):
        """Test validation summary generation."""
        # Add some mock results
        self.validator.results = [
            ValidationResult(ValidationStatus.VALID, "Test 1"),
            ValidationResult(ValidationStatus.WARNING, "Test 2"),
            ValidationResult(ValidationStatus.ERROR, "Test 3"),
        ]
        
        summary = self.validator.get_validation_summary()
        
        assert summary["valid"] == 1
        assert summary["warning"] == 1
        assert summary["error"] == 1
        assert summary["total"] == 3
    
    def test_has_critical_errors(self):
        """Test critical error detection."""
        # No errors
        self.validator.results = [
            ValidationResult(ValidationStatus.VALID, "Test 1"),
            ValidationResult(ValidationStatus.WARNING, "Test 2"),
        ]
        assert not self.validator.has_critical_errors()
        
        # With errors
        self.validator.results.append(
            ValidationResult(ValidationStatus.ERROR, "Test 3")
        )
        assert self.validator.has_critical_errors()


class TestValidateEnvironmentFunction:
    """Test cases for the validate_environment convenience function."""
    
    @patch('odcs_agent.environment.EnvironmentValidator')
    def test_validate_environment_success(self, mock_validator_class):
        """Test validate_environment function with successful validation."""
        mock_validator = Mock()
        mock_validator.has_critical_errors.return_value = False
        mock_validator_class.return_value = mock_validator
        
        result = validate_environment()
        
        assert result is True
        mock_validator.run_full_validation.assert_called_once()
        mock_validator.print_validation_report.assert_called_once()
    
    @patch('odcs_agent.environment.EnvironmentValidator')
    def test_validate_environment_failure(self, mock_validator_class):
        """Test validate_environment function with validation errors."""
        mock_validator = Mock()
        mock_validator.has_critical_errors.return_value = True
        mock_validator_class.return_value = mock_validator
        
        result = validate_environment()
        
        assert result is False


@pytest.mark.unit
class TestValidationResult:
    """Test cases for ValidationResult dataclass."""
    
    def test_validation_result_creation(self):
        """Test ValidationResult creation with all fields."""
        result = ValidationResult(
            status=ValidationStatus.ERROR,
            message="Test message",
            details="Test details",
            fix_suggestion="Test fix"
        )
        
        assert result.status == ValidationStatus.ERROR
        assert result.message == "Test message"
        assert result.details == "Test details"
        assert result.fix_suggestion == "Test fix"
    
    def test_validation_result_minimal(self):
        """Test ValidationResult creation with minimal fields."""
        result = ValidationResult(
            status=ValidationStatus.VALID,
            message="Test message"
        )
        
        assert result.status == ValidationStatus.VALID
        assert result.message == "Test message"
        assert result.details is None
        assert result.fix_suggestion is None