"""
Unit tests for LocalDataContractStorage implementation.

Tests DataContract storage operations including save, load, list, delete,
import, and export functionality with proper error handling.
"""

import pytest
import tempfile
import json
from pathlib import Path
from datetime import datetime

from odcs_agent.storage.local import LocalFileStorage
from odcs_agent.storage.local_impl import LocalDataContractStorage
from odcs_agent.storage.base import StorageError, DataContractNotFoundError
from odcs_agent.models.odcs_models import (
    DataContract, ContractMetadata, SchedulingConfig, 
    TechnicalIngestion, FunctionalIngestion
)

class TestLocalDataContractStorage:
    """Test cases for LocalDataContractStorage class."""

    @pytest.fixture
    def temp_storage(self):
        """Create a temporary storage instance for testing."""
        with tempfile.TemporaryDirectory() as temp_dir:
            file_storage = LocalFileStorage(temp_dir)
            contract_storage = LocalDataContractStorage(file_storage)
            yield contract_storage, temp_dir

    @pytest.fixture
    def sample_contract(self):
        """Create a sample DataContract for testing."""
        return DataContract(
            metadata=ContractMetadata(
                api_version="1.0.0",
                kind="DataContract",
                id="test-contract",
                version="1.0",
                status="active",
                description="Test contract for unit tests",
                owner="test-team",
                contact="test@example.com",
                tags=["test", "sample"]
            ),
            scheduling=SchedulingConfig(
                scheduler="airflow",
                schedule={"cron": "0 2 * * *"},
                timeout=3600
            ),
            technical_ingestion=TechnicalIngestion(
                environment={"type": "production"},
                source={"type": "sql_server", "connection": "test_conn"},
                target={"type": "s3", "bucket": "test-bucket"}
            ),
            functional_ingestion=FunctionalIngestion(
                environment={"type": "production"},
                ingestion={"type": "snapshot", "mode": "full"},
                source={"format": "parquet"},
                target={"table": "test_table"}
            )
        )

    def test_initialization(self, temp_storage):
        """Test storage initialization."""
        storage, temp_dir = temp_storage
        
        # Check that contracts directory was created
        contracts_dir = Path(temp_dir) / "contracts"
        assert contracts_dir.exists()
        
        # Check that metadata file was created
        metadata_file = contracts_dir / "metadata.json"
        assert metadata_file.exists()

    def test_save_datacontract_json(self, temp_storage, sample_contract):
        """Test saving DataContract in JSON format."""
        storage, temp_dir = temp_storage
        
        file_path = storage.save_datacontract(sample_contract, "test-contract", "json")
        
        # Check file was created
        expected_path = f"contracts/test-contract.json"
        assert file_path == expected_path
        
        contract_file = Path(temp_dir) / expected_path
        assert contract_file.exists()
        
        # Verify content is valid JSON
        content = contract_file.read_text()
        parsed = json.loads(content)
        assert parsed["metadata"]["id"] == "test-contract"

    def test_save_datacontract_yaml(self, temp_storage, sample_contract):
        """Test saving DataContract in YAML format."""
        storage, temp_dir = temp_storage
        
        file_path = storage.save_datacontract(sample_contract, "test-contract", "yaml")
        
        # Check file was created
        expected_path = f"contracts/test-contract.yaml"
        assert file_path == expected_path
        
        contract_file = Path(temp_dir) / expected_path
        assert contract_file.exists()
        
        # Verify content contains YAML structure
        content = contract_file.read_text()
        assert "metadata:" in content
        assert "scheduling:" in content

    def test_save_datacontract_invalid_format(self, temp_storage, sample_contract):
        """Test saving with invalid format raises error."""
        storage, _ = temp_storage
        
        with pytest.raises(StorageError, match="Unsupported format"):
            storage.save_datacontract(sample_contract, "test-contract", "xml")

    def test_save_datacontract_invalid_contract(self, temp_storage):
        """Test saving invalid contract raises error."""
        storage, _ = temp_storage
        
        with pytest.raises(StorageError, match="Contract must be a DataContract instance"):
            storage.save_datacontract("not a contract", "test-contract")

    def test_save_datacontract_invalid_id(self, temp_storage, sample_contract):
        """Test saving with invalid contract ID raises error."""
        storage, _ = temp_storage
        
        with pytest.raises(StorageError, match="Contract ID must be a non-empty string"):
            storage.save_datacontract(sample_contract, "")

    def test_load_datacontract_success(self, temp_storage, sample_contract):
        """Test successful DataContract loading."""
        storage, _ = temp_storage
        
        # Save first
        storage.save_datacontract(sample_contract, "test-contract")
        
        # Load and verify
        loaded_contract = storage.load_datacontract("test-contract")
        assert loaded_contract.metadata.id == "test-contract"
        assert loaded_contract.metadata.owner == "test-team"
        assert loaded_contract.scheduling.scheduler == "airflow"

    def test_load_datacontract_not_found(self, temp_storage):
        """Test loading non-existent contract raises error."""
        storage, _ = temp_storage
        
        with pytest.raises(DataContractNotFoundError, match="DataContract not found"):
            storage.load_datacontract("nonexistent-contract")

    def test_load_datacontract_invalid_id(self, temp_storage):
        """Test loading with invalid ID raises error."""
        storage, _ = temp_storage
        
        with pytest.raises(StorageError, match="Contract ID must be a non-empty string"):
            storage.load_datacontract("")

    def test_list_datacontracts_empty(self, temp_storage):
        """Test listing contracts when none exist."""
        storage, _ = temp_storage
        
        contracts = storage.list_datacontracts()
        assert contracts == []

    def test_list_datacontracts_with_contracts(self, temp_storage, sample_contract):
        """Test listing contracts with existing contracts."""
        storage, _ = temp_storage
        
        # Save multiple contracts
        storage.save_datacontract(sample_contract, "contract-1")
        
        # Modify and save another
        sample_contract.metadata.id = "contract-2"
        sample_contract.metadata.owner = "other-team"
        storage.save_datacontract(sample_contract, "contract-2")
        
        contracts = storage.list_datacontracts()
        assert len(contracts) == 2
        
        # Check contracts are sorted by ID
        assert contracts[0]["id"] == "contract-1"
        assert contracts[1]["id"] == "contract-2"
        
        # Check metadata is present
        assert contracts[0]["owner"] == "test-team"
        assert contracts[1]["owner"] == "other-team"

    def test_delete_datacontract_success(self, temp_storage, sample_contract):
        """Test successful DataContract deletion."""
        storage, temp_dir = temp_storage
        
        # Save first
        storage.save_datacontract(sample_contract, "test-contract")
        
        # Verify it exists
        contract_file = Path(temp_dir) / "contracts" / "test-contract.json"
        assert contract_file.exists()
        
        # Delete
        storage.delete_datacontract("test-contract")
        
        # Verify it's gone
        assert not contract_file.exists()
        
        # Verify it's not in the list
        contracts = storage.list_datacontracts()
        assert len(contracts) == 0

    def test_delete_datacontract_not_found(self, temp_storage):
        """Test deleting non-existent contract raises error."""
        storage, _ = temp_storage
        
        with pytest.raises(DataContractNotFoundError, match="DataContract not found"):
            storage.delete_datacontract("nonexistent-contract")

    def test_export_datacontract_json(self, temp_storage, sample_contract):
        """Test exporting DataContract as JSON."""
        storage, _ = temp_storage
        
        # Save first
        storage.save_datacontract(sample_contract, "test-contract")
        
        # Export
        exported_data = storage.export_datacontract("test-contract", "json")
        
        # Verify it's valid JSON bytes
        assert isinstance(exported_data, bytes)
        parsed = json.loads(exported_data.decode('utf-8'))
        assert parsed["metadata"]["id"] == "test-contract"

    def test_export_datacontract_yaml(self, temp_storage, sample_contract):
        """Test exporting DataContract as YAML."""
        storage, _ = temp_storage
        
        # Save first
        storage.save_datacontract(sample_contract, "test-contract")
        
        # Export
        exported_data = storage.export_datacontract("test-contract", "yaml")
        
        # Verify it's valid YAML bytes
        assert isinstance(exported_data, bytes)
        content = exported_data.decode('utf-8')
        assert "metadata:" in content
        assert "id: test-contract" in content

    def test_export_datacontract_invalid_format(self, temp_storage, sample_contract):
        """Test exporting with invalid format raises error."""
        storage, _ = temp_storage
        
        storage.save_datacontract(sample_contract, "test-contract")
        
        with pytest.raises(StorageError, match="Unsupported export format"):
            storage.export_datacontract("test-contract", "xml")

    def test_import_datacontract_json_string(self, temp_storage, sample_contract):
        """Test importing DataContract from JSON string."""
        storage, _ = temp_storage
        
        # Export to get JSON data
        storage.save_datacontract(sample_contract, "original-contract")
        json_data = storage.export_datacontract("original-contract", "json")
        
        # Import as new contract
        imported_id = storage.import_datacontract(json_data.decode('utf-8'), "imported-contract")
        
        assert imported_id == "imported-contract"
        
        # Verify it was imported correctly
        loaded_contract = storage.load_datacontract("imported-contract")
        assert loaded_contract.metadata.owner == "test-team"

    def test_import_datacontract_bytes(self, temp_storage, sample_contract):
        """Test importing DataContract from bytes."""
        storage, _ = temp_storage
        
        # Export to get JSON data
        storage.save_datacontract(sample_contract, "original-contract")
        json_data = storage.export_datacontract("original-contract", "json")
        
        # Import as bytes
        imported_id = storage.import_datacontract(json_data, "imported-contract")
        
        assert imported_id == "imported-contract"

    def test_import_datacontract_auto_id(self, temp_storage, sample_contract):
        """Test importing DataContract with auto-generated ID."""
        storage, _ = temp_storage
        
        # Export to get JSON data
        storage.save_datacontract(sample_contract, "original-contract")
        json_data = storage.export_datacontract("original-contract", "json")
        
        # Import without specifying ID
        imported_id = storage.import_datacontract(json_data.decode('utf-8'))
        
        assert imported_id is not None
        assert len(imported_id) > 0
        
        # Verify it was imported
        loaded_contract = storage.load_datacontract(imported_id)
        assert loaded_contract.metadata.owner == "test-team"

    def test_import_datacontract_invalid_data(self, temp_storage):
        """Test importing invalid data raises error."""
        storage, _ = temp_storage
        
        with pytest.raises(StorageError, match="Failed to parse contract data"):
            storage.import_datacontract("invalid json data")

    def test_import_datacontract_empty_data(self, temp_storage):
        """Test importing empty data raises error."""
        storage, _ = temp_storage
        
        with pytest.raises(StorageError, match="Import data must be non-empty"):
            storage.import_datacontract("")

    def test_import_datacontract_merge(self, temp_storage, sample_contract):
        """Test importing with merge functionality."""
        storage, _ = temp_storage
        
        # Save original contract
        storage.save_datacontract(sample_contract, "test-contract")
        
        # Create partial contract data for merging
        partial_data = {
            "metadata": {
                "api_version": "1.0.0",
                "kind": "DataContract", 
                "id": "test-contract",
                "version": "2.0",  # Updated version
                "status": "active",
                "owner": "updated-team",  # Updated owner
                "contact": "updated@example.com"
            },
            "scheduling": {},  # Empty - should not overwrite
            "technical_ingestion": {},
            "functional_ingestion": {}
        }
        
        # Import with merge
        imported_id = storage.import_datacontract(
            json.dumps(partial_data), 
            "test-contract", 
            merge=True
        )
        
        assert imported_id == "test-contract"
        
        # Verify merge worked
        loaded_contract = storage.load_datacontract("test-contract")
        assert loaded_contract.metadata.owner == "updated-team"  # Should be updated
        assert loaded_contract.metadata.version == "2.0"  # Should be updated
        assert loaded_contract.scheduling.scheduler == "airflow"  # Should be preserved

    def test_export_datacontract_enhanced_validation(self, temp_storage, sample_contract):
        """Test enhanced export validation."""
        storage, _ = temp_storage
        
        # Save contract first
        storage.save_datacontract(sample_contract, "test-contract")
        
        # Test invalid format types
        with pytest.raises(StorageError, match="Export format must be a string"):
            storage.export_datacontract("test-contract", 123)
        
        # Test unsupported format with helpful message
        with pytest.raises(StorageError, match="Supported formats are: json, yaml, yml"):
            storage.export_datacontract("test-contract", "xml")
        
        # Test yml format (should be normalized to yaml)
        exported_data = storage.export_datacontract("test-contract", "yml")
        assert isinstance(exported_data, bytes)
        content = exported_data.decode('utf-8')
        assert "metadata:" in content

    def test_import_datacontract_json_parse_error_with_line_numbers(self, temp_storage):
        """Test JSON parsing error with line number reporting."""
        storage, _ = temp_storage
        
        # Create malformed JSON with error on line 3
        malformed_json = '''
{
  "metadata": {
    "api_version": "1.0.0"
    "kind": "DataContract"
  }
}
'''
        
        with pytest.raises(StorageError) as exc_info:
            storage.import_datacontract(malformed_json)
        
        error_msg = str(exc_info.value)
        assert "JSON parsing error" in error_msg
        assert "line" in error_msg
        assert "column" in error_msg

    def test_import_datacontract_yaml_parse_error_with_line_numbers(self, temp_storage):
        """Test YAML parsing error with line number reporting."""
        storage, _ = temp_storage
        
        # Create malformed YAML
        malformed_yaml = '''
metadata:
  api_version: "1.0.0"
  kind: "DataContract"
  id: "test"
  version: "1.0"
  status: "active"
  owner: "test"
  contact: "test@example.com"
scheduling:
  scheduler: "airflow"
  schedule:
    - invalid: yaml: structure
'''
        
        with pytest.raises(StorageError) as exc_info:
            storage.import_datacontract(malformed_yaml)
        
        error_msg = str(exc_info.value)
        assert "YAML parsing error" in error_msg

    def test_import_datacontract_validation_errors_with_details(self, temp_storage):
        """Test validation errors with detailed field information."""
        storage, _ = temp_storage
        
        # Create contract data missing required fields
        incomplete_data = {
            "metadata": {
                "api_version": "1.0.0",
                # Missing required fields: kind, id, version, status, owner, contact
            },
            "scheduling": {
                "scheduler": "airflow",
                "schedule": {"cron": "0 2 * * *"}
            },
            "technical_ingestion": {
                "environment": {"type": "production"},
                "source": {"type": "sql_server"},
                "target": {"type": "s3"}
            },
            "functional_ingestion": {
                "environment": {"type": "production"},
                "ingestion": {"type": "snapshot"},
                "source": {"format": "parquet"},
                "target": {"table": "test_table"}
            }
        }
        
        with pytest.raises(StorageError) as exc_info:
            storage.import_datacontract(json.dumps(incomplete_data))
        
        error_msg = str(exc_info.value)
        assert "Validation errors" in error_msg
        assert "Field" in error_msg

    def test_import_datacontract_format_detection(self, temp_storage, sample_contract):
        """Test automatic format detection."""
        storage, _ = temp_storage
        
        # Save and export in both formats
        storage.save_datacontract(sample_contract, "test-contract")
        
        json_data = storage.export_datacontract("test-contract", "json")
        yaml_data = storage.export_datacontract("test-contract", "yaml")
        
        # Import without specifying format - should auto-detect
        json_id = storage.import_datacontract(json_data, "imported-json")
        yaml_id = storage.import_datacontract(yaml_data, "imported-yaml")
        
        assert json_id == "imported-json"
        assert yaml_id == "imported-yaml"
        
        # Verify both were imported correctly
        json_contract = storage.load_datacontract("imported-json")
        yaml_contract = storage.load_datacontract("imported-yaml")
        
        assert json_contract.metadata.owner == sample_contract.metadata.owner
        assert yaml_contract.metadata.owner == sample_contract.metadata.owner

    def test_import_datacontract_enhanced_merge(self, temp_storage, sample_contract):
        """Test enhanced merge functionality with conflict resolution."""
        storage, _ = temp_storage
        
        # Save original contract
        storage.save_datacontract(sample_contract, "test-contract")
        
        # Create partial update with only metadata changes
        partial_update = {
            "metadata": {
                "api_version": "1.0.0",
                "kind": "DataContract",
                "id": "test-contract",
                "version": "2.0",
                "status": "deprecated",  # Changed
                "owner": "new-team",     # Changed
                "contact": "new@example.com",  # Changed
                "description": "Updated description"  # New field
            }
            # Other sections intentionally omitted - should be preserved
        }
        
        # Import with merge
        storage.import_datacontract(
            json.dumps(partial_update),
            "test-contract",
            merge=True
        )
        
        # Verify selective merge
        merged_contract = storage.load_datacontract("test-contract")
        
        # Metadata should be updated
        assert merged_contract.metadata.version == "2.0"
        assert merged_contract.metadata.status == "deprecated"
        assert merged_contract.metadata.owner == "new-team"
        assert merged_contract.metadata.description == "Updated description"
        
        # Other sections should be preserved
        assert merged_contract.scheduling.scheduler == "airflow"
        assert merged_contract.technical_ingestion.source["type"] == "sql_server"

    def test_import_datacontract_unicode_handling(self, temp_storage):
        """Test handling of Unicode characters in import data."""
        storage, _ = temp_storage
        
        # Create contract with Unicode characters
        unicode_data = {
            "metadata": {
                "api_version": "1.0.0",
                "kind": "DataContract",
                "id": "unicode-test",
                "version": "1.0",
                "status": "active",
                "owner": "Équipe de données",  # French characters
                "contact": "données@société.fr",
                "description": "Contrato de datos con caracteres especiales: ñáéíóú"
            },
            "scheduling": {
                "scheduler": "airflow",
                "schedule": {"cron": "0 2 * * *"}
            },
            "technical_ingestion": {
                "environment": {"type": "production"},
                "source": {"type": "sql_server"},
                "target": {"type": "s3"}
            },
            "functional_ingestion": {
                "environment": {"type": "production"},
                "ingestion": {"type": "snapshot"},
                "source": {"format": "parquet"},
                "target": {"table": "test_table"}
            }
        }
        
        # Test with string data
        json_str = json.dumps(unicode_data, ensure_ascii=False)
        imported_id = storage.import_datacontract(json_str, "unicode-contract")
        
        # Test with bytes data
        json_bytes = json_str.encode('utf-8')
        imported_id_bytes = storage.import_datacontract(json_bytes, "unicode-contract-bytes")
        
        # Verify both imports worked
        contract1 = storage.load_datacontract("unicode-contract")
        contract2 = storage.load_datacontract("unicode-contract-bytes")
        
        assert contract1.metadata.owner == "Équipe de données"
        assert contract2.metadata.owner == "Équipe de données"
        assert "ñáéíóú" in contract1.metadata.description
        assert "ñáéíóú" in contract2.metadata.description