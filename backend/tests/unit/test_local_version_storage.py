"""
Unit tests for LocalVersionStorage.

Tests version history, rollback functionality, and metadata management.
"""

import shutil
import tempfile
from datetime import datetime
from pathlib import Path

import pytest
from backend.models.odcs_models import (
    ContractMetadata,
    DataContract,
    FunctionalIngestion,
    SchedulingConfig,
    TechnicalIngestion,
)
from backend.storage.base import StorageError, VersionNotFoundError
from backend.storage.local import LocalFileStorage
from backend.storage.version_storage import LocalVersionStorage


@pytest.fixture
def temp_dir():
    """Create a temporary directory for testing."""
    temp_path = tempfile.mkdtemp()
    yield temp_path
    shutil.rmtree(temp_path, ignore_errors=True)


@pytest.fixture
def file_storage(temp_dir):
    """Create a LocalFileStorage instance for testing."""
    return LocalFileStorage(temp_dir)


@pytest.fixture
def version_storage(file_storage):
    """Create a LocalVersionStorage instance for testing."""
    return LocalVersionStorage(file_storage, "versions")


@pytest.fixture
def sample_contract():
    """Create a sample DataContract for testing."""
    return DataContract(
        metadata=ContractMetadata(
            api_version="v1",
            kind="DataContract",
            id="test-contract",
            version="1.0.0",
            status="active",
            description="Test contract",
            owner="test-team",
            contact="test@example.com",
        ),
        scheduling=SchedulingConfig(
            scheduler="airflow", schedule={"cron": "0 0 * * *"}
        ),
        technical_ingestion=TechnicalIngestion(
            environment={"type": "production"},
            source={"system": "sql_server"},
            target={"system": "s3"},
        ),
        functional_ingestion=FunctionalIngestion(
            environment={"type": "production"},
            ingestion={"type": "snapshot", "mode": "full"},
            source={"table": "source_table"},
            target={"table": "target_table"},
        ),
    )


@pytest.fixture
def modified_contract(sample_contract):
    """Create a modified version of the sample contract."""
    contract_dict = sample_contract.model_dump()
    contract_dict["metadata"]["version"] = "1.1.0"
    contract_dict["metadata"]["description"] = "Modified test contract"
    return DataContract(**contract_dict)


class TestLocalVersionStorageInitialization:
    """Test LocalVersionStorage initialization."""

    def test_initialization(self, file_storage, temp_dir):
        """Test that LocalVersionStorage initializes correctly."""
        storage = LocalVersionStorage(file_storage, "versions")
        assert storage.file_storage == file_storage
        assert storage.versions_dir == "versions"

        # Check that versions directory is created
        versions_path = Path(temp_dir) / "versions"
        assert versions_path.exists()
        assert versions_path.is_dir()

    def test_initialization_custom_directory(self, file_storage, temp_dir):
        """Test initialization with custom directory."""
        storage = LocalVersionStorage(file_storage, "custom_versions")
        assert storage.versions_dir == "custom_versions"

        custom_path = Path(temp_dir) / "custom_versions"
        assert custom_path.exists()


class TestSaveVersion:
    """Test save_version functionality."""

    def test_save_version_basic(self, version_storage, sample_contract):
        """Test saving a basic version."""
        version_id = version_storage.save_version("test-contract", sample_contract)

        assert version_id is not None
        assert isinstance(version_id, str)
        assert len(version_id) > 0

    def test_save_version_with_note(self, version_storage, sample_contract):
        """Test saving a version with a note."""
        version_id = version_storage.save_version(
            "test-contract", sample_contract, version_note="Initial version"
        )

        versions = version_storage.list_versions("test-contract")
        assert len(versions) == 1
        assert versions[0]["note"] == "Initial version"

    def test_save_multiple_versions(
        self, version_storage, sample_contract, modified_contract
    ):
        """Test saving multiple versions."""
        version_id_1 = version_storage.save_version(
            "test-contract", sample_contract, version_note="Version 1"
        )

        version_id_2 = version_storage.save_version(
            "test-contract", modified_contract, version_note="Version 2"
        )

        assert version_id_1 != version_id_2

        versions = version_storage.list_versions("test-contract")
        assert len(versions) == 2

    def test_save_version_invalid_contract(self, version_storage):
        """Test saving with invalid contract."""
        with pytest.raises(
            StorageError, match="Contract must be a DataContract instance"
        ):
            version_storage.save_version("test-contract", {"invalid": "data"})

    def test_save_version_empty_contract_id(self, version_storage, sample_contract):
        """Test saving with empty contract ID."""
        with pytest.raises(
            StorageError, match="Contract ID must be a non-empty string"
        ):
            version_storage.save_version("", sample_contract)

    def test_save_version_none_contract_id(self, version_storage, sample_contract):
        """Test saving with None contract ID."""
        with pytest.raises(
            StorageError, match="Contract ID must be a non-empty string"
        ):
            version_storage.save_version(None, sample_contract)

    def test_save_version_creates_metadata(self, version_storage, sample_contract):
        """Test that saving a version creates proper metadata."""
        version_id = version_storage.save_version(
            "test-contract", sample_contract, version_note="Test version"
        )

        versions = version_storage.list_versions("test-contract")
        assert len(versions) == 1

        version_meta = versions[0]
        assert version_meta["version_id"] == version_id
        assert "timestamp" in version_meta
        assert version_meta["note"] == "Test version"
        assert "changes" in version_meta
        assert version_meta["contract_version"] == "1.0.0"
        assert version_meta["contract_status"] == "active"
        assert version_meta["created_by"] == "test-team"


class TestListVersions:
    """Test list_versions functionality."""

    def test_list_versions_empty(self, version_storage):
        """Test listing versions when none exist."""
        versions = version_storage.list_versions("nonexistent-contract")
        assert versions == []

    def test_list_versions_single(self, version_storage, sample_contract):
        """Test listing a single version."""
        version_storage.save_version("test-contract", sample_contract)

        versions = version_storage.list_versions("test-contract")
        assert len(versions) == 1
        assert "version_id" in versions[0]
        assert "timestamp" in versions[0]

    def test_list_versions_chronological_order(
        self, version_storage, sample_contract, modified_contract
    ):
        """Test that versions are listed in chronological order (newest first)."""
        import time

        # Save first version
        version_id_1 = version_storage.save_version(
            "test-contract", sample_contract, version_note="First"
        )

        # Small delay to ensure different timestamps
        time.sleep(0.01)

        # Save second version
        version_id_2 = version_storage.save_version(
            "test-contract", modified_contract, version_note="Second"
        )

        versions = version_storage.list_versions("test-contract")
        assert len(versions) == 2

        # Newest should be first
        assert versions[0]["version_id"] == version_id_2
        assert versions[0]["note"] == "Second"
        assert versions[1]["version_id"] == version_id_1
        assert versions[1]["note"] == "First"

        # Verify timestamps are in descending order
        assert versions[0]["timestamp"] > versions[1]["timestamp"]

    def test_list_versions_invalid_contract_id(self, version_storage):
        """Test listing versions with invalid contract ID."""
        with pytest.raises(
            StorageError, match="Contract ID must be a non-empty string"
        ):
            version_storage.list_versions("")

    def test_list_versions_none_contract_id(self, version_storage):
        """Test listing versions with None contract ID."""
        with pytest.raises(
            StorageError, match="Contract ID must be a non-empty string"
        ):
            version_storage.list_versions(None)


class TestLoadVersion:
    """Test load_version functionality."""

    def test_load_version_basic(self, version_storage, sample_contract):
        """Test loading a basic version."""
        version_id = version_storage.save_version("test-contract", sample_contract)

        loaded_contract = version_storage.load_version("test-contract", version_id)

        assert isinstance(loaded_contract, DataContract)
        assert loaded_contract.metadata.id == sample_contract.metadata.id
        assert loaded_contract.metadata.version == sample_contract.metadata.version

    def test_load_version_preserves_data(self, version_storage, sample_contract):
        """Test that loading a version preserves all data."""
        version_id = version_storage.save_version("test-contract", sample_contract)

        loaded_contract = version_storage.load_version("test-contract", version_id)

        # Compare all sections
        assert (
            loaded_contract.metadata.model_dump()
            == sample_contract.metadata.model_dump()
        )
        assert (
            loaded_contract.scheduling.model_dump()
            == sample_contract.scheduling.model_dump()
        )
        assert (
            loaded_contract.technical_ingestion.model_dump()
            == sample_contract.technical_ingestion.model_dump()
        )
        assert (
            loaded_contract.functional_ingestion.model_dump()
            == sample_contract.functional_ingestion.model_dump()
        )

    def test_load_version_not_found(self, version_storage):
        """Test loading a non-existent version."""
        with pytest.raises(VersionNotFoundError, match="Version .* not found"):
            version_storage.load_version("test-contract", "nonexistent-version")

    def test_load_version_invalid_contract_id(self, version_storage):
        """Test loading with invalid contract ID."""
        with pytest.raises(
            StorageError, match="Contract ID must be a non-empty string"
        ):
            version_storage.load_version("", "version-id")

    def test_load_version_invalid_version_id(self, version_storage):
        """Test loading with invalid version ID."""
        with pytest.raises(StorageError, match="Version ID must be a non-empty string"):
            version_storage.load_version("test-contract", "")

    def test_load_specific_version(
        self, version_storage, sample_contract, modified_contract
    ):
        """Test loading a specific version from multiple versions."""
        version_id_1 = version_storage.save_version("test-contract", sample_contract)
        version_id_2 = version_storage.save_version("test-contract", modified_contract)

        # Load first version
        loaded_v1 = version_storage.load_version("test-contract", version_id_1)
        assert loaded_v1.metadata.version == "1.0.0"
        assert loaded_v1.metadata.description == "Test contract"

        # Load second version
        loaded_v2 = version_storage.load_version("test-contract", version_id_2)
        assert loaded_v2.metadata.version == "1.1.0"
        assert loaded_v2.metadata.description == "Modified test contract"


class TestRollbackToVersion:
    """Test rollback_to_version functionality."""

    def test_rollback_basic(self, version_storage, sample_contract, modified_contract):
        """Test basic rollback functionality."""
        # Save two versions
        version_id_1 = version_storage.save_version("test-contract", sample_contract)
        version_storage.save_version("test-contract", modified_contract)

        # Rollback to first version
        version_storage.rollback_to_version("test-contract", version_id_1)

        # Should now have 3 versions (original 2 + rollback)
        versions = version_storage.list_versions("test-contract")
        assert len(versions) == 3

        # Latest version should be the rollback
        latest = versions[0]
        assert "Rolled back to version" in latest["note"]
        assert version_id_1 in latest["note"]

    def test_rollback_preserves_history(
        self, version_storage, sample_contract, modified_contract
    ):
        """Test that rollback preserves complete version history."""
        version_id_1 = version_storage.save_version("test-contract", sample_contract)
        version_id_2 = version_storage.save_version("test-contract", modified_contract)

        version_storage.rollback_to_version("test-contract", version_id_1)

        versions = version_storage.list_versions("test-contract")
        assert len(versions) == 3

        # All original versions should still exist
        version_ids = [v["version_id"] for v in versions]
        assert version_id_1 in version_ids
        assert version_id_2 in version_ids

    def test_rollback_restores_data(
        self, version_storage, sample_contract, modified_contract
    ):
        """Test that rollback restores the correct data."""
        version_id_1 = version_storage.save_version("test-contract", sample_contract)
        version_storage.save_version("test-contract", modified_contract)

        version_storage.rollback_to_version("test-contract", version_id_1)

        # Load the latest version (the rollback)
        versions = version_storage.list_versions("test-contract")
        latest_version_id = versions[0]["version_id"]
        restored_contract = version_storage.load_version(
            "test-contract", latest_version_id
        )

        # Should match the original contract
        assert restored_contract.metadata.version == sample_contract.metadata.version
        assert (
            restored_contract.metadata.description
            == sample_contract.metadata.description
        )

    def test_rollback_version_not_found(self, version_storage):
        """Test rollback to non-existent version."""
        with pytest.raises(VersionNotFoundError, match="Version .* not found"):
            version_storage.rollback_to_version("test-contract", "nonexistent-version")

    def test_rollback_invalid_contract_id(self, version_storage):
        """Test rollback with invalid contract ID."""
        with pytest.raises(
            StorageError, match="Contract ID must be a non-empty string"
        ):
            version_storage.rollback_to_version("", "version-id")

    def test_rollback_invalid_version_id(self, version_storage):
        """Test rollback with invalid version ID."""
        with pytest.raises(StorageError, match="Version ID must be a non-empty string"):
            version_storage.rollback_to_version("test-contract", "")


class TestVersionMetadata:
    """Test version metadata functionality."""

    def test_metadata_includes_timestamp(self, version_storage, sample_contract):
        """Test that version metadata includes timestamp."""
        before = datetime.now().isoformat()
        version_storage.save_version("test-contract", sample_contract)
        after = datetime.now().isoformat()

        versions = version_storage.list_versions("test-contract")
        timestamp = versions[0]["timestamp"]

        assert before <= timestamp <= after

    def test_metadata_includes_changes(
        self, version_storage, sample_contract, modified_contract
    ):
        """Test that version metadata includes change information."""
        # First version
        version_storage.save_version("test-contract", sample_contract)

        # Second version with changes
        version_storage.save_version("test-contract", modified_contract)

        versions = version_storage.list_versions("test-contract")

        # First version should have "Initial version" summary
        assert versions[1]["changes"]["summary"] == "Initial version"

        # Second version should have changes detected
        assert "changes" in versions[0]
        changes = versions[0]["changes"]
        assert "sections_modified" in changes
        assert "metadata" in changes["sections_modified"]

    def test_metadata_includes_contract_info(self, version_storage, sample_contract):
        """Test that version metadata includes contract information."""
        version_storage.save_version("test-contract", sample_contract)

        versions = version_storage.list_versions("test-contract")
        metadata = versions[0]

        assert metadata["contract_version"] == "1.0.0"
        assert metadata["contract_status"] == "active"
        assert metadata["created_by"] == "test-team"


class TestChangeTracking:
    """Test change tracking functionality."""

    def test_change_tracking_initial_version(self, version_storage, sample_contract):
        """Test change tracking for initial version."""
        version_storage.save_version("test-contract", sample_contract)

        versions = version_storage.list_versions("test-contract")
        changes = versions[0]["changes"]

        assert changes["summary"] == "Initial version"
        assert changes["sections_modified"] == []
        assert changes["fields_changed"] == 0

    def test_change_tracking_metadata_changes(
        self, version_storage, sample_contract, modified_contract
    ):
        """Test change tracking for metadata changes."""
        version_storage.save_version("test-contract", sample_contract)
        version_storage.save_version("test-contract", modified_contract)

        versions = version_storage.list_versions("test-contract")
        changes = versions[0]["changes"]

        assert "metadata" in changes["sections_modified"]
        assert changes["fields_changed"] > 0

    def test_change_tracking_multiple_sections(self, version_storage, sample_contract):
        """Test change tracking when multiple sections are modified."""
        version_storage.save_version("test-contract", sample_contract)

        # Modify multiple sections
        contract_dict = sample_contract.model_dump()
        contract_dict["metadata"]["version"] = "2.0.0"
        contract_dict["scheduling"]["schedule"] = {"cron": "0 12 * * *"}
        modified = DataContract(**contract_dict)

        version_storage.save_version("test-contract", modified)

        versions = version_storage.list_versions("test-contract")
        changes = versions[0]["changes"]

        assert "metadata" in changes["sections_modified"]
        assert "scheduling" in changes["sections_modified"]
        assert len(changes["sections_modified"]) == 2


class TestEdgeCases:
    """Test edge cases and error conditions."""

    def test_multiple_contracts_isolated(self, version_storage, sample_contract):
        """Test that versions for different contracts are isolated."""
        version_storage.save_version("contract-1", sample_contract)
        version_storage.save_version("contract-2", sample_contract)

        versions_1 = version_storage.list_versions("contract-1")
        versions_2 = version_storage.list_versions("contract-2")

        assert len(versions_1) == 1
        assert len(versions_2) == 1
        assert versions_1[0]["version_id"] != versions_2[0]["version_id"]

    def test_version_id_uniqueness(self, version_storage, sample_contract):
        """Test that version IDs are unique."""
        import time

        version_ids = set()
        for _ in range(5):
            version_id = version_storage.save_version("test-contract", sample_contract)
            assert version_id not in version_ids
            version_ids.add(version_id)
            time.sleep(0.001)  # Small delay to ensure unique timestamps

        assert len(version_ids) == 5
