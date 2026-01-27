"""
Unit tests for base ODCS models and validation framework.
"""

import pytest
from pydantic import ValidationError as PydanticValidationError

from odcs_agent.models.base import ODCSBaseModel, ValidationError, ValidationResult


class TestODCSBaseModel:
    """Test ODCSBaseModel base class."""

    def test_base_model_configuration(self):
        """Test base model has correct Pydantic configuration."""
        
        class TestModel(ODCSBaseModel):
            name: str
            value: int
        
        # Test extra fields are forbidden
        with pytest.raises(PydanticValidationError):
            TestModel(name="test", value=42, extra_field="not allowed")
        
        # Test string stripping
        model = TestModel(name="  test  ", value=42)
        assert model.name == "test"
    
    def test_base_model_validation_assignment(self):
        """Test validation on assignment is enabled."""
        
        class TestModel(ODCSBaseModel):
            value: int
        
        model = TestModel(value=42)
        
        # This should trigger validation
        with pytest.raises(PydanticValidationError):
            model.value = "not an integer"


class TestValidationError:
    """Test ValidationError model."""

    def test_validation_error_creation(self):
        """Test creating ValidationError with all fields."""
        error = ValidationError(
            field_path="metadata.id",
            error_type="missing_field",
            message="Field is required",
            suggested_fix="Add the id field",
            error_code="FIELD_REQUIRED",
            current_value=None
        )
        
        assert error.field_path == "metadata.id"
        assert error.error_type == "missing_field"
        assert error.message == "Field is required"
        assert error.suggested_fix == "Add the id field"
        assert error.error_code == "FIELD_REQUIRED"
        assert error.current_value is None

    def test_validation_error_minimal(self):
        """Test creating ValidationError with minimal fields."""
        error = ValidationError(
            field_path="test.field",
            error_type="validation",
            message="Test error"
        )
        
        assert error.field_path == "test.field"
        assert error.error_type == "validation"
        assert error.message == "Test error"
        assert error.suggested_fix is None
        assert error.error_code is None
        assert error.current_value is None


class TestValidationResult:
    """Test ValidationResult model."""

    def test_validation_result_valid(self):
        """Test creating valid ValidationResult."""
        result = ValidationResult(is_valid=True)
        
        assert result.is_valid is True
        assert len(result.errors) == 0
        assert len(result.warnings) == 0
        assert len(result.validation_metadata) == 0
        assert not result.has_errors()
        assert not result.has_warnings()

    def test_validation_result_with_errors(self):
        """Test ValidationResult with errors."""
        error = ValidationError(
            field_path="test.field",
            error_type="validation",
            message="Test error"
        )
        
        result = ValidationResult(
            is_valid=False,
            errors=[error]
        )
        
        assert result.is_valid is False
        assert len(result.errors) == 1
        assert result.has_errors()
        assert not result.has_warnings()

    def test_add_error_method(self):
        """Test adding errors using add_error method."""
        result = ValidationResult(is_valid=True)
        
        result.add_error(
            field_path="test.field",
            message="Test error",
            error_type="validation",
            suggested_fix="Fix the field",
            error_code="TEST_ERROR",
            current_value="invalid"
        )
        
        assert result.is_valid is False
        assert len(result.errors) == 1
        assert result.errors[0].field_path == "test.field"
        assert result.errors[0].message == "Test error"
        assert result.errors[0].suggested_fix == "Fix the field"

    def test_add_warning_method(self):
        """Test adding warnings using add_warning method."""
        result = ValidationResult(is_valid=True)
        
        result.add_warning(
            field_path="test.field",
            message="Test warning",
            suggested_fix="Consider fixing this"
        )
        
        assert result.is_valid is True  # Warnings don't affect validity
        assert len(result.warnings) == 1
        assert result.warnings[0].field_path == "test.field"
        assert result.warnings[0].message == "Test warning"
        assert result.warnings[0].error_type == "warning"

    def test_error_summary(self):
        """Test get_error_summary method."""
        result = ValidationResult(is_valid=True)
        
        # No errors
        assert result.get_error_summary() == "No validation errors"
        
        # Add one error
        result.add_error("field1", "Error 1")
        assert "1 error" in result.get_error_summary()
        
        # Add another error
        result.add_error("field2", "Error 2")
        assert "2 errors" in result.get_error_summary()
        
        # Add warning
        result.add_warning("field3", "Warning 1")
        summary = result.get_error_summary()
        assert "2 errors" in summary
        assert "1 warning" in summary

    @pytest.mark.parametrize("error_count,warning_count,expected_pattern", [
        (0, 0, "No validation errors"),
        (1, 0, "1 error"),
        (2, 0, "2 errors"),
        (1, 1, "1 error, 1 warning"),
        (2, 3, "2 errors, 3 warnings"),
    ])
    def test_error_summary_patterns(self, error_count, warning_count, expected_pattern):
        """Test error summary with different combinations."""
        result = ValidationResult(is_valid=True)
        
        for i in range(error_count):
            result.add_error(f"field{i}", f"Error {i}")
        
        for i in range(warning_count):
            result.add_warning(f"warning_field{i}", f"Warning {i}")
        
        summary = result.get_error_summary()
        assert expected_pattern in summary