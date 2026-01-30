"""
Local filesystem implementation for version history and rollback.

Provides version control functionality for DataContracts with automatic versioning,
chronological ordering, and rollback capabilities.
"""

import json
import logging
from datetime import datetime
from typing import Any

from ..models.odcs_models import DataContract
from .base import (
    BaseStorage,
    DataContractNotFoundError,
    StorageError,
    VersionNotFoundError,
    VersionStorage,
    deserialize_datacontract,
    generate_version_id,
    serialize_datacontract,
)

# Set up logging
logger = logging.getLogger(__name__)


class LocalVersionStorage(VersionStorage):
    """
    Local filesystem implementation of version history storage.

    Stores versions of DataContracts with metadata including timestamps,
    notes, and change tracking. Supports chronological ordering and
    rollback to previous versions.
    """

    def __init__(self, file_storage: BaseStorage, versions_dir: str = "versions"):
        """
        Initialize the version storage.

        Args:
            file_storage: Base storage backend for file operations
            versions_dir: Directory for storing version history
        """
        self.file_storage = file_storage
        self.versions_dir = versions_dir

        # Ensure versions directory exists
        self.file_storage.create_directory(versions_dir)

        logger.info("LocalVersionStorage initialized with directory: %s", versions_dir)

    def _get_contract_versions_dir(self, contract_id: str) -> str:
        """Get the directory path for a contract's versions."""
        return f"{self.versions_dir}/{contract_id}"

    def _get_version_file_path(self, contract_id: str, version_id: str) -> str:
        """Get the file path for a specific version."""
        return f"{self._get_contract_versions_dir(contract_id)}/{version_id}.json"

    def _get_versions_metadata_path(self, contract_id: str) -> str:
        """Get the path to the versions metadata file."""
        return f"{self._get_contract_versions_dir(contract_id)}/versions.json"

    def _load_versions_metadata(self, contract_id: str) -> dict[str, Any]:
        """
        Load versions metadata for a contract.

        Args:
            contract_id: Contract identifier

        Returns:
            Dictionary containing versions metadata
        """
        metadata_path = self._get_versions_metadata_path(contract_id)

        try:
            if self.file_storage.exists(metadata_path):
                content = self.file_storage.read_text(metadata_path)
                return json.loads(content)
            return {"contract_id": contract_id, "versions": []}
        except Exception as exc:
            logger.error(
                "Failed to load versions metadata for %s: %s", contract_id, exc
            )
            return {"contract_id": contract_id, "versions": []}

    def _save_versions_metadata(
        self, contract_id: str, metadata: dict[str, Any]
    ) -> None:
        """
        Save versions metadata for a contract.

        Args:
            contract_id: Contract identifier
            metadata: Metadata dictionary to save

        Raises:
            StorageError: If save operation fails
        """
        metadata_path = self._get_versions_metadata_path(contract_id)

        try:
            content = json.dumps(metadata, indent=2, default=str)
            self.file_storage.write_text(metadata_path, content)
        except Exception as exc:
            logger.error(
                "Failed to save versions metadata for %s: %s", contract_id, exc
            )
            raise StorageError(f"Failed to save versions metadata: {exc}") from exc

    def _calculate_changes(
        self, contract_id: str, new_contract: DataContract
    ) -> dict[str, Any]:
        """
        Calculate changes between the new contract and the latest version.

        Args:
            contract_id: Contract identifier
            new_contract: New contract to compare

        Returns:
            Dictionary describing the changes
        """
        changes = {
            "sections_modified": [],
            "fields_changed": 0,
            "summary": "Initial version",
        }

        try:
            # Get the latest version
            versions = self.list_versions(contract_id)
            if not versions:
                return changes

            latest_version = versions[0]  # Already sorted by timestamp descending
            latest_contract = self.load_version(
                contract_id, latest_version["version_id"]
            )

            # Compare contracts
            new_dict = new_contract.model_dump()
            old_dict = latest_contract.model_dump()

            sections_modified = []
            fields_changed = 0

            for section in [
                "metadata",
                "scheduling",
                "technical_ingestion",
                "functional_ingestion",
            ]:
                if new_dict.get(section) != old_dict.get(section):
                    sections_modified.append(section)
                    # Count changed fields in this section
                    if isinstance(new_dict.get(section), dict) and isinstance(
                        old_dict.get(section), dict
                    ):
                        for key in set(new_dict[section].keys()) | set(
                            old_dict[section].keys()
                        ):
                            if new_dict[section].get(key) != old_dict[section].get(key):
                                fields_changed += 1

            changes["sections_modified"] = sections_modified
            changes["fields_changed"] = fields_changed

            if sections_modified:
                changes["summary"] = (
                    f"Modified sections: {', '.join(sections_modified)}"
                )
            else:
                changes["summary"] = "No changes detected"

        except (VersionNotFoundError, DataContractNotFoundError):
            # If no previous version exists, this is the initial version
            pass
        except Exception as exc:
            logger.warning("Failed to calculate changes for %s: %s", contract_id, exc)
            changes["summary"] = "Changes could not be calculated"

        return changes

    def save_version(
        self, contract_id: str, contract: DataContract, version_note: str | None = None
    ) -> str:
        """
        Save a version of a DataContract with automatic versioning.

        Args:
            contract_id: Contract identifier
            contract: The contract data to version
            version_note: Optional note about this version

        Returns:
            Version identifier

        Raises:
            StorageError: If save operation fails
        """
        if not isinstance(contract, DataContract):
            raise StorageError("Contract must be a DataContract instance")

        if not contract_id or not isinstance(contract_id, str):
            raise StorageError("Contract ID must be a non-empty string")

        try:
            # Ensure contract versions directory exists
            contract_versions_dir = self._get_contract_versions_dir(contract_id)
            self.file_storage.create_directory(contract_versions_dir)

            # Generate version ID
            version_id = generate_version_id()

            # Calculate changes from previous version
            changes = self._calculate_changes(contract_id, contract)

            # Serialize the contract
            serialized_content = serialize_datacontract(contract, "json")

            # Save version file
            version_file_path = self._get_version_file_path(contract_id, version_id)
            self.file_storage.write_text(version_file_path, serialized_content)

            # Update versions metadata
            metadata = self._load_versions_metadata(contract_id)

            version_metadata = {
                "version_id": version_id,
                "timestamp": datetime.now().isoformat(),
                "note": version_note or "",
                "changes": changes,
                "contract_version": contract.metadata.version,
                "contract_status": contract.metadata.status,
                "created_by": contract.metadata.owner,
            }

            if "versions" not in metadata:
                metadata["versions"] = []

            metadata["versions"].append(version_metadata)
            self._save_versions_metadata(contract_id, metadata)

            logger.info("Saved version %s for contract %s", version_id, contract_id)
            return version_id

        except Exception as exc:
            logger.error("Failed to save version for contract %s: %s", contract_id, exc)
            raise StorageError(f"Failed to save version: {exc}") from exc

    def list_versions(self, contract_id: str) -> list[dict[str, Any]]:
        """
        List all versions of a contract in chronological order (newest first).

        Args:
            contract_id: Contract identifier

        Returns:
            List of version metadata dictionaries, sorted by timestamp descending

        Raises:
            StorageError: If list operation fails
        """
        if not contract_id or not isinstance(contract_id, str):
            raise StorageError("Contract ID must be a non-empty string")

        try:
            metadata = self._load_versions_metadata(contract_id)
            versions = metadata.get("versions", [])

            # Sort by timestamp in descending order (newest first)
            sorted_versions = sorted(
                versions, key=lambda v: v.get("timestamp", ""), reverse=True
            )

            logger.info(
                "Listed %d versions for contract %s", len(sorted_versions), contract_id
            )
            return sorted_versions

        except Exception as exc:
            logger.error(
                "Failed to list versions for contract %s: %s", contract_id, exc
            )
            raise StorageError(f"Failed to list versions: {exc}") from exc

    def load_version(self, contract_id: str, version_id: str) -> DataContract:
        """
        Load a specific version of a contract.

        Args:
            contract_id: Contract identifier
            version_id: Version identifier

        Returns:
            The contract at that version

        Raises:
            VersionNotFoundError: If version not found
            StorageError: If load operation fails
        """
        if not contract_id or not isinstance(contract_id, str):
            raise StorageError("Contract ID must be a non-empty string")

        if not version_id or not isinstance(version_id, str):
            raise StorageError("Version ID must be a non-empty string")

        try:
            version_file_path = self._get_version_file_path(contract_id, version_id)

            if not self.file_storage.exists(version_file_path):
                raise VersionNotFoundError(
                    f"Version {version_id} not found for contract {contract_id}"
                )

            content = self.file_storage.read_text(version_file_path)
            contract = deserialize_datacontract(content, "json")

            logger.info("Loaded version %s for contract %s", version_id, contract_id)
            return contract

        except VersionNotFoundError:
            raise
        except Exception as exc:
            logger.error(
                "Failed to load version %s for contract %s: %s",
                version_id,
                contract_id,
                exc,
            )
            raise StorageError(f"Failed to load version: {exc}") from exc

    def rollback_to_version(self, contract_id: str, version_id: str) -> None:
        """
        Rollback a contract to a specific version.

        This creates a new version that is a copy of the specified version,
        preserving the complete version history.

        Args:
            contract_id: Contract identifier
            version_id: Version identifier to rollback to

        Raises:
            VersionNotFoundError: If version not found
            StorageError: If rollback operation fails
        """
        if not contract_id or not isinstance(contract_id, str):
            raise StorageError("Contract ID must be a non-empty string")

        if not version_id or not isinstance(version_id, str):
            raise StorageError("Version ID must be a non-empty string")

        try:
            # Load the target version
            contract = self.load_version(contract_id, version_id)

            # Save as a new version with a note about the rollback
            rollback_note = f"Rolled back to version {version_id}"
            new_version_id = self.save_version(contract_id, contract, rollback_note)

            logger.info(
                "Rolled back contract %s to version %s (new version: %s)",
                contract_id,
                version_id,
                new_version_id,
            )

        except VersionNotFoundError:
            raise
        except Exception as exc:
            logger.error(
                "Failed to rollback contract %s to version %s: %s",
                contract_id,
                version_id,
                exc,
            )
            raise StorageError(f"Failed to rollback to version: {exc}") from exc


__all__ = ["LocalVersionStorage"]
