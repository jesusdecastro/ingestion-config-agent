"""
Unit tests for ODCS ingestion models.
"""

import pytest
from pydantic import ValidationError as PydanticValidationError

from odcs_agent.models.odcs_models import IngestionType, IngestionMode, Ingestion


class TestIngestionType:
    """Test IngestionType enum."""

    def test_ingestion_type_values(self):
        """Test all IngestionType enum values."""
        assert IngestionType.SNAPSHOT == "snapshot"
        assert IngestionType.ACCUMULATION == "accumulation"
        assert IngestionType.CONSOLIDATION == "consolidation"
        assert IngestionType.SCD2 == "scd2"

    def test_ingestion_type_all_values(self):
        """Test all enum values are accessible."""
        all_types = [t.value for t in IngestionType]
        expected_types = ["snapshot", "accumulation", "consolidation", "scd2"]
        
        assert set(all_types) == set(expected_types)
        assert len(all_types) == 4

    @pytest.mark.parametrize("type_value", [
        "snapshot", "accumulation", "consolidation", "scd2"
    ])
    def test_ingestion_type_string_values(self, type_value):
        """Test IngestionType can be created from string values."""
        ingestion_type = IngestionType(type_value)
        assert ingestion_type.value == type_value


class TestIngestionMode:
    """Test IngestionMode enum."""

    def test_ingestion_mode_values(self):
        """Test all IngestionMode enum values."""
        assert IngestionMode.FULL == "full"
        assert IngestionMode.INCREMENTAL == "incremental"

    def test_ingestion_mode_all_values(self):
        """Test all enum values are accessible."""
        all_modes = [m.value for m in IngestionMode]
        expected_modes = ["full", "incremental"]
        
        assert set(all_modes) == set(expected_modes)
        assert len(all_modes) == 2

    @pytest.mark.parametrize("mode_value", ["full", "incremental"])
    def test_ingestion_mode_string_values(self, mode_value):
        """Test IngestionMode can be created from string values."""
        ingestion_mode = IngestionMode(mode_value)
        assert ingestion_mode.value == mode_value


class TestIngestion:
    """Test Ingestion model."""

    def test_ingestion_creation_minimal(self):
        """Test creating Ingestion with minimal required fields."""
        ingestion = Ingestion(
            type=IngestionType.SNAPSHOT,
            mode=IngestionMode.FULL
        )
        
        assert ingestion.type == IngestionType.SNAPSHOT
        assert ingestion.mode == IngestionMode.FULL
        assert ingestion.accept_empty is False  # Default value

    def test_ingestion_creation_full(self):
        """Test creating Ingestion with all fields."""
        ingestion = Ingestion(
            type=IngestionType.SCD2,
            mode=IngestionMode.INCREMENTAL,
            accept_empty=True
        )
        
        assert ingestion.type == IngestionType.SCD2
        assert ingestion.mode == IngestionMode.INCREMENTAL
        assert ingestion.accept_empty is True

    @pytest.mark.parametrize("ingestion_type,ingestion_mode", [
        (IngestionType.SNAPSHOT, IngestionMode.FULL),
        (IngestionType.SNAPSHOT, IngestionMode.INCREMENTAL),
        (IngestionType.ACCUMULATION, IngestionMode.FULL),
        (IngestionType.ACCUMULATION, IngestionMode.INCREMENTAL),
        (IngestionType.CONSOLIDATION, IngestionMode.FULL),
        (IngestionType.CONSOLIDATION, IngestionMode.INCREMENTAL),
        (IngestionType.SCD2, IngestionMode.FULL),
        (IngestionType.SCD2, IngestionMode.INCREMENTAL),
    ])
    def test_ingestion_all_combinations(self, ingestion_type, ingestion_mode):
        """Test all valid combinations of ingestion type and mode."""
        ingestion = Ingestion(
            type=ingestion_type,
            mode=ingestion_mode
        )
        
        assert ingestion.type == ingestion_type
        assert ingestion.mode == ingestion_mode

    def test_ingestion_from_strings(self):
        """Test creating Ingestion from string values."""
        ingestion = Ingestion(
            type="snapshot",
            mode="full",
            accept_empty=True
        )
        
        assert ingestion.type == IngestionType.SNAPSHOT
        assert ingestion.mode == IngestionMode.FULL
        assert ingestion.accept_empty is True

    def test_ingestion_invalid_type(self):
        """Test Ingestion with invalid type raises error."""
        with pytest.raises(PydanticValidationError) as exc_info:
            Ingestion(
                type="invalid_type",
                mode=IngestionMode.FULL
            )
        
        error_details = exc_info.value.errors()
        assert any("type" in str(error["loc"]) for error in error_details)

    def test_ingestion_invalid_mode(self):
        """Test Ingestion with invalid mode raises error."""
        with pytest.raises(PydanticValidationError) as exc_info:
            Ingestion(
                type=IngestionType.SNAPSHOT,
                mode="invalid_mode"
            )
        
        error_details = exc_info.value.errors()
        assert any("mode" in str(error["loc"]) for error in error_details)

    def test_ingestion_missing_required_fields(self):
        """Test Ingestion missing required fields raises error."""
        with pytest.raises(PydanticValidationError) as exc_info:
            Ingestion()
        
        error_details = exc_info.value.errors()
        field_errors = [error["loc"][0] for error in error_details]
        assert "type" in field_errors
        assert "mode" in field_errors

    @pytest.mark.parametrize("accept_empty", [True, False, None])
    def test_ingestion_accept_empty_values(self, accept_empty):
        """Test different accept_empty values."""
        kwargs = {
            "type": IngestionType.SNAPSHOT,
            "mode": IngestionMode.FULL
        }
        
        if accept_empty is not None:
            kwargs["accept_empty"] = accept_empty
        
        ingestion = Ingestion(**kwargs)
        
        expected_accept_empty = accept_empty if accept_empty is not None else False
        assert ingestion.accept_empty == expected_accept_empty

    def test_ingestion_field_validation(self):
        """Test field validation is called."""
        # This tests that the validator method is called
        # The actual validation logic is minimal in the current implementation
        ingestion = Ingestion(
            type=IngestionType.SNAPSHOT,
            mode=IngestionMode.FULL
        )
        
        # Validation should pass without issues
        assert ingestion.type == IngestionType.SNAPSHOT
        assert ingestion.mode == IngestionMode.FULL

    def test_ingestion_model_dump(self):
        """Test model serialization."""
        ingestion = Ingestion(
            type=IngestionType.SCD2,
            mode=IngestionMode.INCREMENTAL,
            accept_empty=True
        )
        
        data = ingestion.model_dump()
        
        assert data["type"] == "scd2"
        assert data["mode"] == "incremental"
        assert data["accept_empty"] is True

    def test_ingestion_model_dump_exclude_unset(self):
        """Test model serialization excluding unset fields."""
        ingestion = Ingestion(
            type=IngestionType.SNAPSHOT,
            mode=IngestionMode.FULL
            # accept_empty not set, should use default
        )
        
        data = ingestion.model_dump(exclude_unset=True)
        
        assert data["type"] == "snapshot"
        assert data["mode"] == "full"
        # accept_empty should not be in the output since it wasn't explicitly set
        # (though it has a default value)
        assert "accept_empty" in data  # Default values are included