"""
Unit tests for ODCS data models and validators.
"""

import pytest
from pydantic import ValidationError

from odcs_agent.models import (
    ContractMetadata,
    SchedulingConfig,
    TechnicalIngestion,
    FunctionalIngestion,
    DataContract,
    ValidationResult,
    Template,
    IngestionType,
    IngestionMode,
)
from odcs_agent.models.validators import (
    ContractMetadataValidator,
    SchedulingValidator,
    TechnicalIngestionValidator,
    FunctionalIngestionValidator,
    DataContractValidator,
)


class TestODCSModels:
    """Test ODCS data models."""

    def test_contract_metadata_creation(self, sample_metadata):
        """Test creating ContractMetadata from valid data."""
        metadata = ContractMetadata(**sample_metadata)

        assert metadata.api_version == "1.0.0"
        assert metadata.kind == "DataContract"
        assert metadata.id == "test-contract-001"
        assert metadata.owner == "test-team"
        assert metadata.contact == "test@example.com"

    def test_scheduling_config_creation(self, sample_scheduling):
        """Test creating SchedulingConfig from valid data."""
        scheduling = SchedulingConfig(**sample_scheduling)

        assert scheduling.scheduler == "airflow"
        assert scheduling.timeout == 3600
        assert "frequency" in scheduling.schedule

    def test_technical_ingestion_creation(self, sample_technical_ingestion):
        """Test creating TechnicalIngestion from valid data."""
        tech_ingestion = TechnicalIngestion(**sample_technical_ingestion)

        assert tech_ingestion.source["type"] == "sql_server"
        assert tech_ingestion.target["type"] == "s3"
        assert "name" in tech_ingestion.environment

    def test_functional_ingestion_creation(self, sample_functional_ingestion):
        """Test creating FunctionalIngestion from valid data."""
        func_ingestion = FunctionalIngestion(**sample_functional_ingestion)

        assert func_ingestion.ingestion["type"] == "snapshot"
        assert func_ingestion.ingestion["mode"] == "full"
        assert func_ingestion.target["database"] == "analytics"

    def test_complete_datacontract_creation(self, sample_datacontract):
        """Test creating complete DataContract from valid data."""
        contract = DataContract(**sample_datacontract)

        assert contract.metadata.id == "test-contract-001"
        assert contract.scheduling.scheduler == "airflow"
        assert contract.technical_ingestion.source["type"] == "sql_server"
        assert contract.functional_ingestion.ingestion["type"] == "snapshot"


class TestValidators:
    """Test Pydantic validators."""

    def test_metadata_validator_valid_data(self, sample_metadata):
        """Test metadata validator with valid data."""
        validator = ContractMetadataValidator(**sample_metadata)

        assert validator.api_version == "1.0.0"
        assert validator.kind == "DataContract"
        assert validator.status == "active"

    def test_metadata_validator_invalid_email(self, sample_metadata):
        """Test metadata validator with invalid email."""
        sample_metadata["contact"] = "invalid-email"

        with pytest.raises(ValidationError) as exc_info:
            ContractMetadataValidator(**sample_metadata)

        assert "contact" in str(exc_info.value)

    def test_metadata_validator_invalid_version(self, sample_metadata):
        """Test metadata validator with invalid version format."""
        sample_metadata["version"] = "invalid-version"

        with pytest.raises(ValidationError) as exc_info:
            ContractMetadataValidator(**sample_metadata)

        assert "version" in str(exc_info.value)

    def test_metadata_validator_invalid_status(self, sample_metadata):
        """Test metadata validator with invalid status."""
        sample_metadata["status"] = "invalid-status"

        with pytest.raises(ValidationError) as exc_info:
            ContractMetadataValidator(**sample_metadata)

        assert "status" in str(exc_info.value)

    def test_scheduling_validator_valid_data(self, sample_scheduling):
        """Test scheduling validator with valid data."""
        validator = SchedulingValidator(**sample_scheduling)

        assert validator.scheduler == "airflow"
        assert validator.timeout == 3600

    def test_scheduling_validator_invalid_timeout(self, sample_scheduling):
        """Test scheduling validator with invalid timeout."""
        sample_scheduling["timeout"] = -1

        with pytest.raises(ValidationError) as exc_info:
            SchedulingValidator(**sample_scheduling)

        assert "timeout" in str(exc_info.value)

    def test_technical_ingestion_validator_missing_source_fields(
        self, sample_technical_ingestion
    ):
        """Test technical ingestion validator with missing source fields."""
        del sample_technical_ingestion["source"]["type"]

        with pytest.raises(ValidationError) as exc_info:
            TechnicalIngestionValidator(**sample_technical_ingestion)

        assert "Missing required source field: type" in str(exc_info.value)

    def test_functional_ingestion_validator_valid_data(
        self, sample_functional_ingestion
    ):
        """Test functional ingestion validator with valid data."""
        validator = FunctionalIngestionValidator(**sample_functional_ingestion)

        assert validator.ingestion["type"] == "snapshot"
        assert validator.ingestion["mode"] == "full"

    def test_functional_ingestion_validator_invalid_type(
        self, sample_functional_ingestion
    ):
        """Test functional ingestion validator with invalid ingestion type."""
        sample_functional_ingestion["ingestion"]["type"] = "invalid-type"

        with pytest.raises(ValidationError) as exc_info:
            FunctionalIngestionValidator(**sample_functional_ingestion)

        assert "Invalid ingestion type" in str(exc_info.value)

    def test_functional_ingestion_validator_invalid_mode(
        self, sample_functional_ingestion
    ):
        """Test functional ingestion validator with invalid ingestion mode."""
        sample_functional_ingestion["ingestion"]["mode"] = "invalid-mode"

        with pytest.raises(ValidationError) as exc_info:
            FunctionalIngestionValidator(**sample_functional_ingestion)

        assert "Invalid ingestion mode" in str(exc_info.value)

    def test_datacontract_validator_full_validation(self, sample_datacontract):
        """Test complete DataContract validation."""
        validator = DataContractValidator(**sample_datacontract)
        result = validator.validate_full()

        assert result.is_valid is True
        assert len(result.errors) == 0


class TestSystemModels:
    """Test system models."""

    def test_validation_result_creation(self):
        """Test creating ValidationResult."""
        from odcs_agent.models import ValidationError

        error = ValidationError(
            field="test_field",
            message="Test error message",
            expected_type="str",
            current_value=123,
        )

        result = ValidationResult(
            is_valid=False, errors=[error], warnings=["Test warning"]
        )

        assert result.is_valid is False
        assert len(result.errors) == 1
        assert result.errors[0].field == "test_field"
        assert len(result.warnings) == 1

    def test_template_creation(self):
        """Test creating Template model."""
        template_data = {
            "id": "test-template-001",
            "name": "Test Template",
            "description": "A test template for unit testing",
            "category": "testing",
            "industry": "technology",
            "use_case": "unit testing",
            "template_data": {"test": "data"},
            "created_by": "test-user",
            "created_at": "2024-01-01T00:00:00Z",
        }

        template = Template(**template_data)

        assert template.id == "test-template-001"
        assert template.name == "Test Template"
        assert template.category == "testing"
        assert template.template_data == {"test": "data"}


class TestEnums:
    """Test enum definitions."""

    def test_ingestion_type_enum(self):
        """Test IngestionType enum values."""
        assert IngestionType.SNAPSHOT == "snapshot"
        assert IngestionType.ACCUMULATION == "accumulation"
        assert IngestionType.CONSOLIDATION == "consolidation"

        # Test all values are valid
        valid_types = [t.value for t in IngestionType]
        assert "snapshot" in valid_types
        assert "accumulation" in valid_types
        assert "consolidation" in valid_types

    def test_ingestion_mode_enum(self):
        """Test IngestionMode enum values."""
        assert IngestionMode.FULL == "full"
        assert IngestionMode.INCREMENTAL == "incremental"

        # Test all values are valid
        valid_modes = [m.value for m in IngestionMode]
        assert "full" in valid_modes
        assert "incremental" in valid_modes
