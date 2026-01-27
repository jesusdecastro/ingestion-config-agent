"""
Unit tests for ODCS validators.
"""

import json
import pytest
from unittest.mock import patch

from odcs_agent.models.validators import ODCSValidator
from odcs_agent.models.base import ValidationResult


class TestODCSValidator:
    """Test ODCSValidator class."""

    @pytest.fixture
    def validator(self):
        """Create validator instance for testing."""
        return ODCSValidator()

    @pytest.fixture
    def minimal_contract_data(self):
        """Sample minimal contract data."""
        return {
            "metadata": {
                "id": "test-contract-001",
                "version": "1.0.0",
                "owner": "data-team",
                "description": "Test contract"
            },
            "ingestion": {
                "type": "snapshot",
                "mode": "full",
                "accept_empty": False
            }
        }

    @pytest.fixture
    def full_contract_data(self):
        """Sample full contract data."""
        return {
            "metadata": {
                "api_version": "1.0.0",
                "kind": "DataContract",
                "id": "full-contract-001",
                "version": "1.0.0",
                "status": "active",
                "owner": "data-team",
                "contact": "team@company.com"
            },
            "scheduling": {
                "scheduler": "airflow",
                "schedule": {"frequency": "daily"}
            },
            "technical_ingestion": {
                "environment": {"platform": "databricks"},
                "source": {"type": "sql_server", "connection": "prod"},
                "target": {"type": "s3", "bucket": "data-lake"}
            },
            "functional_ingestion": {
                "environment": {"platform": "databricks"},
                "ingestion": {"type": "snapshot", "mode": "full"},
                "source": {"table": "customers"},
                "target": {"table": "dim_customers"}
            }
        }

    def test_validate_minimal_contract_success(self, validator, minimal_contract_data):
        """Test successful validation of minimal contract."""
        result = validator.validate_datacontract(minimal_contract_data)
        
        assert result.is_valid is True
        assert len(result.errors) == 0
        assert result.validation_metadata["contract_type"] == "MinimalDataContract"
        assert "validation_timestamp" in result.validation_metadata

    def test_validate_minimal_contract_with_warnings(self, validator):
        """Test minimal contract validation with business rule warnings."""
        contract_data = {
            "metadata": {
                "id": "test-contract",
                "version": "1.0.0",
                "owner": "team"
            },
            "ingestion": {
                "type": "scd2",  # This should trigger a warning with full mode
                "mode": "full"
            }
        }
        
        result = validator.validate_datacontract(contract_data)
        
        assert result.is_valid is True
        assert len(result.errors) == 0
        assert len(result.warnings) == 1
        assert "SCD2 ingestion type typically uses incremental mode" in result.warnings[0].message

    def test_validate_full_contract_success(self, validator, full_contract_data):
        """Test successful validation of full contract."""
        result = validator.validate_datacontract(full_contract_data)
        
        assert result.is_valid is True
        assert len(result.errors) == 0
        assert result.validation_metadata["contract_type"] == "DataContract"

    def test_validate_contract_from_json_string(self, validator, minimal_contract_data):
        """Test validation from JSON string input."""
        json_string = json.dumps(minimal_contract_data)
        result = validator.validate_datacontract(json_string)
        
        assert result.is_valid is True
        assert len(result.errors) == 0

    def test_validate_contract_invalid_json(self, validator):
        """Test validation with invalid JSON string."""
        invalid_json = '{"metadata": {"id": "test"'  # Missing closing braces
        result = validator.validate_datacontract(invalid_json)
        
        assert result.is_valid is False
        assert len(result.errors) == 1
        assert result.errors[0].field_path == "root"
        assert result.errors[0].error_type == "parse_error"
        assert "Invalid JSON format" in result.errors[0].message

    def test_validate_contract_missing_required_fields(self, validator):
        """Test validation with missing required fields."""
        invalid_contract = {
            "metadata": {
                # Missing required fields
            },
            "ingestion": {
                "type": "snapshot"
                # Missing mode
            }
        }
        
        result = validator.validate_datacontract(invalid_contract)
        
        assert result.is_valid is False
        assert len(result.errors) > 0
        
        # Check that errors contain field paths
        error_paths = [error.field_path for error in result.errors]
        assert any("metadata" in path for path in error_paths)
        assert any("ingestion" in path for path in error_paths)

    def test_validate_contract_invalid_enum_values(self, validator):
        """Test validation with invalid enum values."""
        invalid_contract = {
            "metadata": {
                "id": "test",
                "version": "1.0.0",
                "owner": "team"
            },
            "ingestion": {
                "type": "invalid_type",
                "mode": "invalid_mode"
            }
        }
        
        result = validator.validate_datacontract(invalid_contract)
        
        assert result.is_valid is False
        assert len(result.errors) > 0

    def test_validate_ingestion_config_success(self, validator):
        """Test successful ingestion config validation."""
        ingestion_data = {
            "type": "snapshot",
            "mode": "full",
            "accept_empty": True
        }
        
        result = validator.validate_ingestion_config(ingestion_data)
        
        assert result.is_valid is True
        assert len(result.errors) == 0

    def test_validate_ingestion_config_missing_fields(self, validator):
        """Test ingestion config validation with missing required fields."""
        ingestion_data = {
            "accept_empty": True
            # Missing type and mode
        }
        
        result = validator.validate_ingestion_config(ingestion_data)
        
        assert result.is_valid is False
        assert len(result.errors) == 2
        
        error_messages = [error.message for error in result.errors]
        assert any("Missing required field: type" in msg for msg in error_messages)
        assert any("Missing required field: mode" in msg for msg in error_messages)

    def test_validate_ingestion_config_invalid_type(self, validator):
        """Test ingestion config validation with invalid type."""
        ingestion_data = {
            "type": "invalid_type",
            "mode": "full"
        }
        
        result = validator.validate_ingestion_config(ingestion_data)
        
        assert result.is_valid is False
        assert len(result.errors) == 1
        assert result.errors[0].field_path == "ingestion.type"
        assert "Invalid ingestion type" in result.errors[0].message
        assert result.errors[0].current_value == "invalid_type"

    def test_validate_ingestion_config_invalid_mode(self, validator):
        """Test ingestion config validation with invalid mode."""
        ingestion_data = {
            "type": "snapshot",
            "mode": "invalid_mode"
        }
        
        result = validator.validate_ingestion_config(ingestion_data)
        
        assert result.is_valid is False
        assert len(result.errors) == 1
        assert result.errors[0].field_path == "ingestion.mode"
        assert "Invalid ingestion mode" in result.errors[0].message

    def test_is_minimal_contract_detection(self, validator):
        """Test _is_minimal_contract method."""
        # Minimal contract (has metadata and ingestion, no scheduling)
        minimal_data = {
            "metadata": {"id": "test"},
            "ingestion": {"type": "snapshot", "mode": "full"}
        }
        assert validator._is_minimal_contract(minimal_data) is True
        
        # Full contract (has scheduling)
        full_data = {
            "metadata": {"id": "test"},
            "ingestion": {"type": "snapshot", "mode": "full"},
            "scheduling": {"scheduler": "airflow"}
        }
        assert validator._is_minimal_contract(full_data) is False
        
        # Invalid structure
        invalid_data = {
            "metadata": {"id": "test"}
            # Missing ingestion
        }
        assert validator._is_minimal_contract(invalid_data) is False

    @pytest.mark.parametrize("error_type,expected_fix", [
        ("missing", "Add the required field: test_field"),
        ("string_type", "Provide a string value"),
        ("int_parsing", "Provide a valid integer"),
        ("enum", "Use one of the allowed enum values"),
        ("unknown_type", None),
    ])
    def test_get_suggested_fix(self, validator, error_type, expected_fix):
        """Test _get_suggested_fix method."""
        error = {
            "type": error_type,
            "loc": ["test_field"]
        }
        
        fix = validator._get_suggested_fix(error)
        assert fix == expected_fix

    def test_validation_with_system_error(self, validator):
        """Test validation handles unexpected system errors."""
        # Mock an exception during validation
        with patch('odcs_agent.models.validators.MinimalDataContract') as mock_model:
            mock_model.side_effect = Exception("Unexpected error")
            
            result = validator.validate_datacontract({"metadata": {"id": "test"}})
            
            assert result.is_valid is False
            assert len(result.errors) == 1
            assert result.errors[0].error_type == "system_error"
            assert "Unexpected validation error" in result.errors[0].message

    def test_validation_timestamp_generation(self, validator):
        """Test that validation timestamp is generated."""
        with patch('odcs_agent.models.validators.datetime') as mock_datetime:
            mock_datetime.utcnow.return_value.isoformat.return_value = "2024-01-01T12:00:00"
            
            timestamp = validator._get_timestamp()
            assert timestamp == "2024-01-01T12:00:00"