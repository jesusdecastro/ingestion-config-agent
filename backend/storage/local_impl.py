"""
Local filesystem storage implementation.

Provides concrete implementations of storage interfaces for local development,
including DataContract storage, template management, version control, and
knowledge base operations.
"""

import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Any

import yaml

from ..models.odcs_models import DataContract
from .base import (
    BaseStorage,
    DataContractNotFoundError,
    DataContractStorage,
    StorageError,
    deserialize_datacontract,
    generate_contract_id,
    serialize_datacontract,
)

# Set up logging
logger = logging.getLogger(__name__)


class LocalDataContractStorage(DataContractStorage):
    """
    Local filesystem implementation of DataContract storage.

    Stores DataContracts as JSON and YAML files with metadata tracking,
    proper error handling, and support for import/export operations.
    """

    def __init__(self, file_storage: BaseStorage, contracts_dir: str = "contracts"):
        """
        Initialize the DataContract storage.

        Args:
            file_storage: Base storage backend for file operations
            contracts_dir: Directory for storing contracts
        """
        self.file_storage = file_storage
        self.contracts_dir = contracts_dir
        self.metadata_file = f"{contracts_dir}/metadata.json"

        # Ensure contracts directory exists
        self.file_storage.create_directory(contracts_dir)

        # Initialize metadata file if it doesn't exist
        if not self.file_storage.exists(self.metadata_file):
            self._save_metadata({})

        logger.info(
            "LocalDataContractStorage initialized with directory: %s", contracts_dir
        )

    def _get_contract_path(self, contract_id: str, format: str = "json") -> str:
        """Get the file path for a contract."""
        extension = "json" if format.lower() == "json" else "yaml"
        return f"{self.contracts_dir}/{contract_id}.{extension}"

    def _load_metadata(self) -> dict[str, Any]:
        """Load contracts metadata."""
        try:
            if self.file_storage.exists(self.metadata_file):
                content = self.file_storage.read_text(self.metadata_file)
                return json.loads(content)
            return {}
        except Exception as exc:
            logger.error("Failed to load metadata: %s", exc)
            return {}

    def _save_metadata(self, metadata: dict[str, Any]) -> None:
        """Save contracts metadata."""
        try:
            content = json.dumps(metadata, indent=2, default=str)
            self.file_storage.write_text(self.metadata_file, content)
        except Exception as exc:
            logger.error("Failed to save metadata: %s", exc)
            raise StorageError(f"Failed to save metadata: {exc}") from exc

    def _update_contract_metadata(
        self, contract_id: str, contract: DataContract
    ) -> None:
        """Update metadata for a contract."""
        metadata = self._load_metadata()

        contract_metadata = {
            "id": contract_id,
            "name": getattr(contract.metadata, "name", contract_id),
            "description": contract.metadata.description,
            "owner": contract.metadata.owner,
            "contact": contract.metadata.contact,
            "version": contract.metadata.version,
            "status": contract.metadata.status,
            "tags": getattr(contract.metadata, "tags", []),
            "created_at": metadata.get(contract_id, {}).get(
                "created_at", datetime.now().isoformat()
            ),
            "updated_at": datetime.now().isoformat(),
            "api_version": contract.metadata.api_version,
            "kind": contract.metadata.kind,
        }

        metadata[contract_id] = contract_metadata
        self._save_metadata(metadata)

    def save_datacontract(
        self, contract: DataContract, contract_id: str, format: str = "json"
    ) -> str:
        """
        Save a DataContract to local storage.

        Args:
            contract: The DataContract to save
            contract_id: Unique identifier for the contract
            format: Output format ('json' or 'yaml')

        Returns:
            Path where the contract was saved

        Raises:
            StorageError: If save operation fails
        """
        if not isinstance(contract, DataContract):
            raise StorageError("Contract must be a DataContract instance")

        if not contract_id or not isinstance(contract_id, str):
            raise StorageError("Contract ID must be a non-empty string")

        if format.lower() not in ["json", "yaml"]:
            raise StorageError(f"Unsupported format: {format}")

        try:
            # Serialize the contract
            serialized_content = serialize_datacontract(contract, format)

            # Save to file
            file_path = self._get_contract_path(contract_id, format)
            self.file_storage.write_text(file_path, serialized_content)

            # Update metadata
            self._update_contract_metadata(contract_id, contract)

            logger.info("Saved DataContract %s to %s", contract_id, file_path)
            return file_path

        except Exception as exc:
            logger.error("Failed to save DataContract %s: %s", contract_id, exc)
            raise StorageError(
                f"Failed to save DataContract {contract_id}: {exc}"
            ) from exc

    def load_datacontract(self, contract_id: str) -> DataContract:
        """
        Load a DataContract from local storage.

        Args:
            contract_id: Unique identifier for the contract

        Returns:
            The loaded DataContract

        Raises:
            DataContractNotFoundError: If contract not found
            StorageError: If load operation fails
        """
        if not contract_id or not isinstance(contract_id, str):
            raise StorageError("Contract ID must be a non-empty string")

        # Try JSON first, then YAML
        for format in ["json", "yaml"]:
            file_path = self._get_contract_path(contract_id, format)
            if self.file_storage.exists(file_path):
                try:
                    content = self.file_storage.read_text(file_path)
                    contract = deserialize_datacontract(content, format)
                    logger.info(
                        "Loaded DataContract %s from %s", contract_id, file_path
                    )
                    return contract
                except Exception as exc:
                    logger.error(
                        "Failed to parse DataContract %s from %s: %s",
                        contract_id,
                        file_path,
                        exc,
                    )
                    raise StorageError(
                        f"Failed to parse DataContract {contract_id}: {exc}"
                    ) from exc

        raise DataContractNotFoundError(f"DataContract not found: {contract_id}")

    def list_datacontracts(self) -> list[dict[str, Any]]:
        """
        List all available DataContracts.

        Returns:
            List of contract metadata dictionaries
        """
        try:
            metadata = self._load_metadata()
            contracts = []

            # Get all contract files
            json_files = self.file_storage.list_files(self.contracts_dir, "*.json")
            yaml_files = self.file_storage.list_files(self.contracts_dir, "*.yaml")

            # Extract contract IDs from filenames
            contract_ids = set()
            for file_path in json_files + yaml_files:
                filename = Path(file_path).name
                if filename != "metadata.json":
                    contract_id = filename.rsplit(".", 1)[0]
                    contract_ids.add(contract_id)

            # Build contract list with metadata
            for contract_id in sorted(contract_ids):
                contract_meta = metadata.get(contract_id, {})

                # If no metadata exists, try to extract from contract file
                if not contract_meta:
                    try:
                        contract = self.load_datacontract(contract_id)
                        self._update_contract_metadata(contract_id, contract)
                        contract_meta = metadata.get(contract_id, {})
                    except Exception as exc:
                        logger.warning(
                            "Failed to load metadata for contract %s: %s",
                            contract_id,
                            exc,
                        )
                        contract_meta = {"id": contract_id, "error": str(exc)}

                contracts.append(contract_meta)

            logger.info("Listed %d DataContracts", len(contracts))
            return contracts

        except Exception as exc:
            logger.error("Failed to list DataContracts: %s", exc)
            raise StorageError(f"Failed to list DataContracts: {exc}") from exc

    def delete_datacontract(self, contract_id: str) -> None:
        """
        Delete a DataContract from local storage.

        Args:
            contract_id: Unique identifier for the contract

        Raises:
            DataContractNotFoundError: If contract not found
            StorageError: If delete operation fails
        """
        if not contract_id or not isinstance(contract_id, str):
            raise StorageError("Contract ID must be a non-empty string")

        try:
            # Check if contract exists
            found = False
            for format in ["json", "yaml"]:
                file_path = self._get_contract_path(contract_id, format)
                if self.file_storage.exists(file_path):
                    self.file_storage.delete(file_path)
                    found = True
                    logger.info("Deleted DataContract file: %s", file_path)

            if not found:
                raise DataContractNotFoundError(
                    f"DataContract not found: {contract_id}"
                )

            # Remove from metadata
            metadata = self._load_metadata()
            if contract_id in metadata:
                del metadata[contract_id]
                self._save_metadata(metadata)
                logger.info("Removed DataContract %s from metadata", contract_id)

        except DataContractNotFoundError:
            raise
        except Exception as exc:
            logger.error("Failed to delete DataContract %s: %s", contract_id, exc)
            raise StorageError(
                f"Failed to delete DataContract {contract_id}: {exc}"
            ) from exc

    def export_datacontract(self, contract_id: str, format: str = "json") -> bytes:
        """Export a DataContract with enhanced validation."""
        # Enhanced format validation
        if not isinstance(format, str):
            raise StorageError("Export format must be a string")

        format_lower = format.lower().strip()
        if format_lower not in ["json", "yaml", "yml"]:
            raise StorageError(
                f"Unsupported export format: '{format}'. "
                f"Supported formats are: json, yaml, yml"
            )

        # Normalize yml to yaml
        if format_lower == "yml":
            format_lower = "yaml"

        if not contract_id or not isinstance(contract_id, str):
            raise StorageError("Contract ID must be a non-empty string")

        try:
            # Load the contract
            contract = self.load_datacontract(contract_id)

            # Validate contract before export
            if not contract:
                raise StorageError(f"Contract {contract_id} is empty or invalid")

            # Serialize in requested format with validation
            serialized_content = serialize_datacontract(contract, format_lower)

            # Validate serialized content
            if not serialized_content or not serialized_content.strip():
                raise StorageError(
                    f"Serialization produced empty content for contract {contract_id}"
                )

            logger.info(
                "Exported DataContract %s as %s (%d bytes)",
                contract_id,
                format_lower,
                len(serialized_content),
            )
            return serialized_content.encode("utf-8")

        except DataContractNotFoundError:
            raise
        except StorageError:
            raise
        except Exception as exc:
            logger.error("Failed to export DataContract %s: %s", contract_id, exc)
            raise StorageError(
                f"Failed to export DataContract {contract_id}: {exc}"
            ) from exc

    def import_datacontract(
        self, data: str | bytes, contract_id: str | None = None, merge: bool = False
    ) -> str:
        """Import a DataContract with enhanced parsing and validation."""
        try:
            # Input validation
            if data is None:
                raise StorageError("Import data cannot be None")

            # Convert bytes to string if necessary
            if isinstance(data, bytes):
                try:
                    data = data.decode("utf-8")
                except UnicodeDecodeError as exc:
                    raise StorageError(f"Failed to decode bytes data: {exc}") from exc

            if not isinstance(data, str):
                raise StorageError(
                    f"Import data must be string or bytes, got {type(data)}"
                )

            if not data.strip():
                raise StorageError("Import data must be non-empty")

            # Simple format detection
            data_stripped = data.strip()
            if data_stripped.startswith("{"):
                detected_format = "json"
            else:
                detected_format = "yaml"

            logger.info("Detected format: %s", detected_format)

            # Parse data
            try:
                if detected_format == "json":
                    parsed_data = json.loads(data)
                else:
                    parsed_data = yaml.safe_load(data)
            except (json.JSONDecodeError, yaml.YAMLError) as exc:
                raise StorageError(
                    f"Failed to parse {detected_format.upper()} data: {exc}"
                ) from exc

            # Handle merge operation
            if merge and contract_id:
                try:
                    existing_contract = self.load_datacontract(contract_id)
                    existing_data = existing_contract.model_dump()

                    # Simple merge - update metadata fields, replace other sections
                    for section, section_data in parsed_data.items():
                        if section == "metadata" and section in existing_data:
                            existing_data[section].update(section_data)
                        elif section_data:
                            existing_data[section] = section_data

                    contract = DataContract(**existing_data)
                    logger.info("Merging with existing contract %s", contract_id)

                except DataContractNotFoundError:
                    logger.info(
                        "Contract %s not found for merge, creating new contract",
                        contract_id,
                    )
                    contract = DataContract(**parsed_data)
            else:
                # Normal parsing - create contract from parsed data
                try:
                    contract = DataContract(**parsed_data)
                except Exception as exc:
                    raise StorageError(
                        f"Failed to create DataContract from imported data: {exc}"
                    ) from exc

            # Generate contract ID if not provided
            if contract_id is None:
                contract_id = generate_contract_id(contract)
                logger.info("Generated contract ID: %s", contract_id)

            # Validate contract ID
            if not contract_id or not isinstance(contract_id, str):
                raise StorageError("Contract ID must be a non-empty string")

            # Save the contract
            self.save_datacontract(contract, contract_id)

            logger.info("Successfully imported DataContract as %s", contract_id)
            return contract_id

        except StorageError:
            raise
        except Exception as exc:
            logger.error("Unexpected error during import: %s", exc)
            raise StorageError(f"Unexpected error during import: {exc}") from exc


__all__ = ["LocalDataContractStorage"]
