"""
Property-based tests for ODCS validation determinism.

These tests use Hypothesis to generate diverse DataContract structures
and verify that validation is deterministic and consistent.
"""

import json
from typing import Any, Dict

import pytest
from hypothesis import assume, given, settings
from hypothesis import strategies as st

from backend.models.odcs_models import IngestionMode, IngestionType
from backend.models.validators import ODCSValidator


# Test data generators
@st.composite
def valid_ingestion_type(draw):
    """Generate valid ingestion type values."""
    return draw(st.sampled_from([t.value for t in IngestionType]))


@st.composite
def valid_ingestion_mode(draw):
    """Generate valid ingestion mode values."""
    return draw(st.sampled_from([m.value for m in IngestionMode]))


@st.composite
def minimal_metadata_strategy(draw):
    """Generate minimal contract metadata."""
    return {
        "id": draw(st.text(min_size=1, max_size=50).filter(lambda x: x.strip())),
        "version": draw(st.text(min_size=1, max_size=20).filter(lambda x: x.strip())),
        "owner": draw(st.text(min_size=1, max_size=30).filter(lambda x: x.strip())),
        "description": draw(st.one_of(st.none(), st.text(min_size=0, max_size=200))),
    }


@st.composite
def minimal_ingestion_strategy(draw):
    """Generate minimal ingestion configuration."""
    return {
        "type": draw(valid_ingestion_type()),
        "mode": draw(valid_ingestion_mode()),
        "accept_empty": draw(st.booleans()),
        "source_table": draw(st.one_of(st.none(), st.text(min_size=1, max_size=50))),
        "target_table": draw(st.one_of(st.none(), st.text(min_size=1, max_size=50))),
    }


@st.composite
def minimal_contract_strategy(draw):
    """Generate minimal DataContract structure."""
    return {
        "metadata": draw(minimal_metadata_strategy()),
        "ingestion": draw(minimal_ingestion_strategy()),
        "additional_config": draw(
            st.dictionaries(
                st.text(min_size=1, max_size=20),
                st.one_of(st.text(), st.integers(), st.booleans()),
                max_size=5,
            )
        ),
    }


@st.composite
def invalid_contract_strategy(draw):
    """Generate invalid DataContract structures."""
    strategy = draw(
        st.one_of(
            [
                # Missing required fields
                st.fixed_dict(
                    {
                        "metadata": st.dictionaries(
                            st.text(min_size=1, max_size=10),
                            st.text(),
                            max_size=2,  # Missing required fields
                        )
                    }
                ),
                # Invalid enum values
                st.fixed_dict(
                    {
                        "metadata": minimal_metadata_strategy(),
                        "ingestion": st.fixed_dict(
                            {
                                "type": st.text().filter(
                                    lambda x: x not in [t.value for t in IngestionType]
                                ),
                                "mode": valid_ingestion_mode(),
                            }
                        ),
                    }
                ),
                # Empty required fields
                st.fixed_dict(
                    {
                        "metadata": st.fixed_dict(
                            {
                                "id": st.just(""),  # Empty ID
                                "version": st.text(min_size=1),
                                "owner": st.text(min_size=1),
                            }
                        ),
                        "ingestion": minimal_ingestion_strategy(),
                    }
                ),
            ]
        )
    )
    return strategy


class TestValidationDeterminism:
    """Property-based tests for validation determinism."""

    @pytest.fixture
    def validator(self):
        """Create validator instance for testing."""
        return ODCSValidator()

    @given(minimal_contract_strategy())
    @settings(max_examples=100, deadline=5000)
    def test_validation_determinism(self, validator, contract_data):
        """Test that validation results are deterministic.

        **Validates: Requirements FR-1.5, FR-6.1**

        Property: ∀ contract, validate(contract) = validate(contract)
        """
        # Validate the same contract multiple times
        result1 = validator.validate_datacontract(contract_data)
        result2 = validator.validate_datacontract(contract_data)
        result3 = validator.validate_datacontract(contract_data)

        # Results should be identical
        assert result1.is_valid == result2.is_valid == result3.is_valid
        assert len(result1.errors) == len(result2.errors) == len(result3.errors)
        assert len(result1.warnings) == len(result2.warnings) == len(result3.warnings)

        # Error messages should be identical
        for i, error in enumerate(result1.errors):
            if i < len(result2.errors):
                assert error.field_path == result2.errors[i].field_path
                assert error.error_type == result2.errors[i].error_type
                assert error.message == result2.errors[i].message

    @given(minimal_contract_strategy())
    @settings(max_examples=50, deadline=5000)
    def test_json_serialization_determinism(self, validator, contract_data):
        """Test that JSON serialization doesn't affect validation determinism.

        Property: validate(contract) = validate(json.loads(json.dumps(contract)))
        """
        # Validate original data
        result1 = validator.validate_datacontract(contract_data)

        # Serialize to JSON and back
        json_string = json.dumps(contract_data)
        deserialized_data = json.loads(json_string)
        result2 = validator.validate_datacontract(deserialized_data)

        # Results should be identical
        assert result1.is_valid == result2.is_valid
        assert len(result1.errors) == len(result2.errors)
        assert len(result1.warnings) == len(result2.warnings)

    @given(minimal_contract_strategy())
    @settings(max_examples=50, deadline=5000)
    def test_valid_contracts_pass_validation(self, validator, contract_data):
        """Test that structurally valid contracts pass validation.

        **Validates: Requirements FR-1.2, FR-6.3**

        Property: ∀ valid_contract, validate(valid_contract).is_valid = True
        """
        # Filter out contracts that would be invalid due to empty required fields
        assume(contract_data["metadata"]["id"].strip() != "")
        assume(contract_data["metadata"]["version"].strip() != "")
        assume(contract_data["metadata"]["owner"].strip() != "")

        result = validator.validate_datacontract(contract_data)

        # Valid structure should pass validation (may have warnings)
        assert result.is_valid is True

    @given(invalid_contract_strategy())
    @settings(max_examples=50, deadline=5000)
    def test_invalid_contracts_fail_validation(self, validator, contract_data):
        """Test that invalid contracts fail validation.

        **Validates: Requirements FR-1.5, FR-1.6**

        Property: ∀ invalid_contract, len(validate(invalid_contract).errors) > 0
        """
        result = validator.validate_datacontract(contract_data)

        # Invalid contracts should have errors
        assert result.is_valid is False
        assert len(result.errors) > 0

    @given(
        st.dictionaries(
            st.text(min_size=1, max_size=10),
            st.one_of(st.text(), st.integers(), st.booleans()),
            min_size=1,
            max_size=5,
        )
    )
    @settings(max_examples=30, deadline=3000)
    def test_ingestion_config_validation_determinism(self, validator, ingestion_data):
        """Test ingestion config validation determinism.

        Property: ∀ ingestion_config, validate_ingestion(config) = validate_ingestion(config)
        """
        result1 = validator.validate_ingestion_config(ingestion_data)
        result2 = validator.validate_ingestion_config(ingestion_data)

        assert result1.is_valid == result2.is_valid
        assert len(result1.errors) == len(result2.errors)

    @given(minimal_contract_strategy())
    @settings(max_examples=30, deadline=3000)
    def test_validation_metadata_consistency(self, validator, contract_data):
        """Test that validation metadata is consistently generated.

        Property: validation metadata contains expected fields
        """
        assume(contract_data["metadata"]["id"].strip() != "")
        assume(contract_data["metadata"]["version"].strip() != "")
        assume(contract_data["metadata"]["owner"].strip() != "")

        result = validator.validate_datacontract(contract_data)

        # Validation metadata should contain expected fields
        assert "contract_type" in result.validation_metadata
        assert "validation_timestamp" in result.validation_metadata
        assert result.validation_metadata["contract_type"] in [
            "MinimalDataContract",
            "DataContract",
        ]

    @given(st.text(min_size=1, max_size=100))
    @settings(max_examples=20, deadline=2000)
    def test_invalid_json_handling_determinism(self, validator, invalid_json):
        """Test that invalid JSON is handled deterministically.

        Property: invalid JSON always produces parse errors
        """
        # Filter out valid JSON strings
        try:
            json.loads(invalid_json)
            assume(False)  # Skip if it's actually valid JSON
        except json.JSONDecodeError:
            pass  # This is what we want to test

        result1 = validator.validate_datacontract(invalid_json)
        result2 = validator.validate_datacontract(invalid_json)

        # Both results should be invalid with parse errors
        assert result1.is_valid is False
        assert result2.is_valid is False
        assert len(result1.errors) > 0
        assert len(result2.errors) > 0
        assert (
            result1.errors[0].error_type
            == result2.errors[0].error_type
            == "parse_error"
        )

    @given(minimal_ingestion_strategy())
    @settings(max_examples=50, deadline=3000)
    def test_business_rules_consistency(self, validator, ingestion_data):
        """Test that business rule validation is consistent.

        Property: business rules produce consistent warnings
        """
        # Create a minimal contract with the ingestion data
        contract_data = {
            "metadata": {
                "id": "test-contract",
                "version": "1.0.0",
                "owner": "test-team",
            },
            "ingestion": ingestion_data,
        }

        result1 = validator.validate_datacontract(contract_data)
        result2 = validator.validate_datacontract(contract_data)

        # Warning counts should be consistent
        assert len(result1.warnings) == len(result2.warnings)

        # Warning messages should be identical
        for i, warning in enumerate(result1.warnings):
            if i < len(result2.warnings):
                assert warning.message == result2.warnings[i].message

    @given(minimal_contract_strategy())
    @settings(max_examples=20, deadline=3000)
    def test_error_structure_consistency(self, validator, contract_data):
        """Test that error structures are consistent.

        Property: error objects have required fields
        """
        result = validator.validate_datacontract(contract_data)

        # All errors should have required fields
        for error in result.errors:
            assert hasattr(error, "field_path")
            assert hasattr(error, "error_type")
            assert hasattr(error, "message")
            assert isinstance(error.field_path, str)
            assert isinstance(error.error_type, str)
            assert isinstance(error.message, str)

        # All warnings should have required fields
        for warning in result.warnings:
            assert hasattr(warning, "field_path")
            assert hasattr(warning, "error_type")
            assert hasattr(warning, "message")
            assert warning.error_type == "warning"
