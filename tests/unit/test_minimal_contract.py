"""
Unit tests for minimal ODCS DataContract models.
"""

import pytest
from pydantic import ValidationError as PydanticValidationError

from odcs_agent.models.minimal_contract import (
    MinimalContractMetadata,
    MinimalIngestionConfig,
    MinimalDataContract
)
from odcs_agent.models.odcs_models import IngestionType, IngestionMode


class TestMinimalContractMetadata:
    """Test MinimalContractMetadata model."""

    def test_minimal_metadata_creation(self):
        """Test creating minimal metadata with required fields."""
        metadata = MinimalContractMetadata(
            id="test-contract-001",
            version="1.0.0",
            owner="data-team"
        )
        
        assert metadata.id == "test-contract-001"
        assert metadata.version == "1.0.0"
        assert metadata.owner == "data-team"
        assert metadata.description is None

    def test_minimal_metadata_with_description(self):
        """Test creating minimal metadata with optional description."""
        metadata = MinimalContractMetadata(
            id="test-contract-002",
            version="2.1.0",
            owner="analytics-team",
            description="Test contract for analytics"
        )
        
        assert metadata.id == "test-contract-002"
        assert metadata.version == "2.1.0"
        assert metadata.owner == "analytics-team"
        assert metadata.description == "Test contract for analytics"

    def test_minimal_metadata_id_validation(self):
        """Test ID validation strips whitespace and rejects empty."""
        # Test whitespace stripping
        metadata = MinimalContractMetadata(
            id="  test-contract  ",
            version="1.0.0",
            owner="team"
        )
        assert metadata.id == "test-contract"
        
        # Test empty ID rejection
        with pytest.raises(PydanticValidationError) as exc_info:
            MinimalContractMetadata(
                id="",
                version="1.0.0",
                owner="team"
            )
        
        assert "Contract ID cannot be empty" in str(exc_info.value)
        
        # Test whitespace-only ID rejection
        with pytest.raises(PydanticValidationError) as exc_info:
            MinimalContractMetadata(
                id="   ",
                version="1.0.0",
                owner="team"
            )
        
        assert "Contract ID cannot be empty" in str(exc_info.value)

    def test_minimal_metadata_owner_validation(self):
        """Test owner validation strips whitespace and rejects empty."""
        # Test whitespace stripping
        metadata = MinimalContractMetadata(
            id="test-contract",
            version="1.0.0",
            owner="  data-team  "
        )
        assert metadata.owner == "data-team"
        
        # Test empty owner rejection
        with pytest.raises(PydanticValidationError) as exc_info:
            MinimalContractMetadata(
                id="test-contract",
                version="1.0.0",
                owner=""
            )
        
        assert "Contract owner cannot be empty" in str(exc_info.value)

    def test_minimal_metadata_missing_required_fields(self):
        """Test missing required fields raise validation errors."""
        with pytest.raises(PydanticValidationError) as exc_info:
            MinimalContractMetadata()
        
        error_details = exc_info.value.errors()
        required_fields = [error["loc"][0] for error in error_details]
        assert "id" in required_fields
        assert "version" in required_fields
        assert "owner" in required_fields


class TestMinimalIngestionConfig:
    """Test MinimalIngestionConfig model."""

    def test_minimal_ingestion_creation(self):
        """Test creating minimal ingestion config."""
        ingestion = MinimalIngestionConfig(
            type=IngestionType.SNAPSHOT,
            mode=IngestionMode.FULL
        )
        
        assert ingestion.type == IngestionType.SNAPSHOT
        assert ingestion.mode == IngestionMode.FULL
        assert ingestion.accept_empty is False
        assert ingestion.source_table is None
        assert ingestion.target_table is None

    def test_minimal_ingestion_with_tables(self):
        """Test creating ingestion config with table names."""
        ingestion = MinimalIngestionConfig(
            type=IngestionType.SCD2,
            mode=IngestionMode.INCREMENTAL,
            accept_empty=True,
            source_table="source_customers",
            target_table="dim_customers"
        )
        
        assert ingestion.type == IngestionType.SCD2
        assert ingestion.mode == IngestionMode.INCREMENTAL
        assert ingestion.accept_empty is True
        assert ingestion.source_table == "source_customers"
        assert ingestion.target_table == "dim_customers"

    @pytest.mark.parametrize("ingestion_type,ingestion_mode", [
        (IngestionType.SNAPSHOT, IngestionMode.FULL),
        (IngestionType.ACCUMULATION, IngestionMode.INCREMENTAL),
        (IngestionType.CONSOLIDATION, IngestionMode.FULL),
        (IngestionType.SCD2, IngestionMode.INCREMENTAL),
    ])
    def test_minimal_ingestion_combinations(self, ingestion_type, ingestion_mode):
        """Test various ingestion type and mode combinations."""
        ingestion = MinimalIngestionConfig(
            type=ingestion_type,
            mode=ingestion_mode
        )
        
        assert ingestion.type == ingestion_type
        assert ingestion.mode == ingestion_mode

    def test_minimal_ingestion_invalid_enum_values(self):
        """Test invalid enum values raise validation errors."""
        with pytest.raises(PydanticValidationError):
            MinimalIngestionConfig(
                type="invalid_type",
                mode=IngestionMode.FULL
            )
        
        with pytest.raises(PydanticValidationError):
            MinimalIngestionConfig(
                type=IngestionType.SNAPSHOT,
                mode="invalid_mode"
            )


class TestMinimalDataContract:
    """Test MinimalDataContract model."""

    @pytest.fixture
    def sample_metadata(self):
        """Sample metadata for testing."""
        return {
            "id": "test-contract-001",
            "version": "1.0.0",
            "owner": "data-team",
            "description": "Test contract"
        }

    @pytest.fixture
    def sample_ingestion(self):
        """Sample ingestion config for testing."""
        return {
            "type": "snapshot",
            "mode": "full",
            "accept_empty": False,
            "source_table": "customers",
            "target_table": "dim_customers"
        }

    def test_minimal_contract_creation(self, sample_metadata, sample_ingestion):
        """Test creating minimal DataContract."""
        contract = MinimalDataContract(
            metadata=sample_metadata,
            ingestion=sample_ingestion
        )
        
        assert contract.metadata.id == "test-contract-001"
        assert contract.metadata.owner == "data-team"
        assert contract.ingestion.type == IngestionType.SNAPSHOT
        assert contract.ingestion.mode == IngestionMode.FULL
        assert len(contract.additional_config) == 0

    def test_minimal_contract_with_additional_config(self, sample_metadata, sample_ingestion):
        """Test creating contract with additional configuration."""
        additional_config = {
            "custom_field": "custom_value",
            "settings": {"debug": True}
        }
        
        contract = MinimalDataContract(
            metadata=sample_metadata,
            ingestion=sample_ingestion,
            additional_config=additional_config
        )
        
        assert contract.additional_config == additional_config
        assert contract.additional_config["custom_field"] == "custom_value"

    def test_contract_summary(self, sample_metadata, sample_ingestion):
        """Test get_contract_summary method."""
        contract = MinimalDataContract(
            metadata=sample_metadata,
            ingestion=sample_ingestion
        )
        
        summary = contract.get_contract_summary()
        expected = "Contract test-contract-001 v1.0.0 (snapshot/full)"
        assert summary == expected

    def test_validate_business_rules_scd2_full(self):
        """Test business rule validation for SCD2 with full mode."""
        contract = MinimalDataContract(
            metadata={
                "id": "test-scd2",
                "version": "1.0.0",
                "owner": "team"
            },
            ingestion={
                "type": "scd2",
                "mode": "full"
            }
        )
        
        violations = contract.validate_business_rules()
        assert len(violations) == 1
        assert "SCD2 ingestion type typically uses incremental mode" in violations[0]

    def test_validate_business_rules_snapshot_incremental(self):
        """Test business rule validation for snapshot with incremental mode."""
        contract = MinimalDataContract(
            metadata={
                "id": "test-snapshot",
                "version": "1.0.0",
                "owner": "team"
            },
            ingestion={
                "type": "snapshot",
                "mode": "incremental"
            }
        )
        
        violations = contract.validate_business_rules()
        assert len(violations) == 1
        assert "Snapshot ingestion with incremental mode is unusual" in violations[0]

    def test_validate_business_rules_no_violations(self):
        """Test business rule validation with no violations."""
        contract = MinimalDataContract(
            metadata={
                "id": "test-good",
                "version": "1.0.0",
                "owner": "team"
            },
            ingestion={
                "type": "snapshot",
                "mode": "full"
            }
        )
        
        violations = contract.validate_business_rules()
        assert len(violations) == 0

    @pytest.mark.parametrize("ingestion_type,ingestion_mode,expected_violations", [
        ("snapshot", "full", 0),
        ("snapshot", "incremental", 1),
        ("accumulation", "full", 0),
        ("accumulation", "incremental", 0),
        ("consolidation", "full", 0),
        ("consolidation", "incremental", 0),
        ("scd2", "full", 1),
        ("scd2", "incremental", 0),
    ])
    def test_business_rules_all_combinations(self, ingestion_type, ingestion_mode, expected_violations):
        """Test business rules for all ingestion combinations."""
        contract = MinimalDataContract(
            metadata={
                "id": "test-contract",
                "version": "1.0.0",
                "owner": "team"
            },
            ingestion={
                "type": ingestion_type,
                "mode": ingestion_mode
            }
        )
        
        violations = contract.validate_business_rules()
        assert len(violations) == expected_violations

    def test_minimal_contract_model_dump(self, sample_metadata, sample_ingestion):
        """Test contract serialization."""
        contract = MinimalDataContract(
            metadata=sample_metadata,
            ingestion=sample_ingestion
        )
        
        data = contract.model_dump()
        
        assert data["metadata"]["id"] == "test-contract-001"
        assert data["ingestion"]["type"] == "snapshot"
        assert data["ingestion"]["mode"] == "full"
        assert "additional_config" in data

    def test_minimal_contract_missing_required_sections(self):
        """Test contract creation with missing required sections."""
        with pytest.raises(PydanticValidationError) as exc_info:
            MinimalDataContract()
        
        error_details = exc_info.value.errors()
        required_fields = [error["loc"][0] for error in error_details]
        assert "metadata" in required_fields
        assert "ingestion" in required_fields