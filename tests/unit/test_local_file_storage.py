"""
Unit tests for LocalFileStorage implementation.

Tests the core file operations, path validation, error handling,
and support for both absolute and relative paths.
"""

import pytest
import tempfile
import os
import json
from pathlib import Path
from unittest.mock import patch, mock_open

from odcs_agent.storage.local import LocalFileStorage, LocalStorageManager
from odcs_agent.storage.base import StorageError


class TestLocalFileStorage:
    """Test cases for LocalFileStorage class."""

    @pytest.fixture
    def temp_storage(self):
        """Create a temporary storage instance for testing."""
        with tempfile.TemporaryDirectory() as temp_dir:
            storage = LocalFileStorage(temp_dir)
            yield storage, temp_dir

    def test_initialization_with_relative_path(self):
        """Test storage initialization with relative path."""
        with tempfile.TemporaryDirectory() as temp_dir:
            rel_path = os.path.relpath(temp_dir)
            storage = LocalFileStorage(rel_path)
            assert storage.base_path.exists()
            assert storage.base_path.is_dir()

    def test_initialization_with_absolute_path(self):
        """Test storage initialization with absolute path."""
        with tempfile.TemporaryDirectory() as temp_dir:
            storage = LocalFileStorage(temp_dir)
            assert storage.base_path == Path(temp_dir).resolve()
            assert storage.base_path.exists()

    def test_initialization_creates_directory(self):
        """Test that initialization creates the base directory if it doesn't exist."""
        with tempfile.TemporaryDirectory() as temp_dir:
            new_dir = os.path.join(temp_dir, "new_storage")
            storage = LocalFileStorage(new_dir)
            assert Path(new_dir).exists()
            assert storage.base_path == Path(new_dir).resolve()

    def test_initialization_failure(self):
        """Test initialization failure with invalid path."""
        with patch('pathlib.Path.mkdir', side_effect=PermissionError("Access denied")):
            with pytest.raises(StorageError, match="Failed to initialize storage"):
                LocalFileStorage("/invalid/path")

    def test_path_validation_empty_path(self, temp_storage):
        """Test path validation with empty path."""
        storage, _ = temp_storage
        with pytest.raises(StorageError, match="Path must be a non-empty string"):
            storage._resolve_path("")

    def test_path_validation_none_path(self, temp_storage):
        """Test path validation with None path."""
        storage, _ = temp_storage
        with pytest.raises(StorageError, match="Path must be a non-empty string"):
            storage._resolve_path(None)

    def test_path_validation_directory_traversal(self, temp_storage):
        """Test path validation prevents directory traversal."""
        storage, _ = temp_storage
        with pytest.raises(StorageError, match="Unsafe relative path"):
            storage._resolve_path("../../../etc/passwd")

    def test_path_validation_relative_path(self, temp_storage):
        """Test path validation with safe relative path."""
        storage, temp_dir = temp_storage
        resolved = storage._resolve_path("test/file.txt")
        expected = Path(temp_dir) / "test" / "file.txt"
        assert resolved == expected.resolve()

    def test_path_validation_absolute_path(self, temp_storage):
        """Test path validation with absolute path."""
        storage, _ = temp_storage
        with tempfile.NamedTemporaryFile() as temp_file:
            resolved = storage._resolve_path(temp_file.name)
            assert resolved == Path(temp_file.name).resolve()

    def test_exists_file_exists(self, temp_storage):
        """Test exists() returns True for existing file."""
        storage, temp_dir = temp_storage
        test_file = Path(temp_dir) / "test.txt"
        test_file.write_text("test content")
        
        assert storage.exists("test.txt") is True

    def test_exists_file_not_exists(self, temp_storage):
        """Test exists() returns False for non-existing file."""
        storage, _ = temp_storage
        assert storage.exists("nonexistent.txt") is False

    def test_exists_directory_not_file(self, temp_storage):
        """Test exists() returns False for directory."""
        storage, temp_dir = temp_storage
        test_dir = Path(temp_dir) / "testdir"
        test_dir.mkdir()
        
        assert storage.exists("testdir") is False

    def test_read_text_success(self, temp_storage):
        """Test successful text reading."""
        storage, temp_dir = temp_storage
        test_content = "Hello, World!\nThis is a test file."
        test_file = Path(temp_dir) / "test.txt"
        test_file.write_text(test_content, encoding='utf-8')
        
        result = storage.read_text("test.txt")
        assert result == test_content

    def test_read_text_file_not_found(self, temp_storage):
        """Test reading non-existent file raises StorageError."""
        storage, _ = temp_storage
        with pytest.raises(StorageError, match="File not found"):
            storage.read_text("nonexistent.txt")

    def test_read_text_directory_not_file(self, temp_storage):
        """Test reading directory raises StorageError."""
        storage, temp_dir = temp_storage
        test_dir = Path(temp_dir) / "testdir"
        test_dir.mkdir()
        
        with pytest.raises(StorageError, match="Path is not a file"):
            storage.read_text("testdir")

    def test_read_text_encoding_error(self, temp_storage):
        """Test reading file with encoding error."""
        storage, temp_dir = temp_storage
        test_file = Path(temp_dir) / "binary.txt"
        test_file.write_bytes(b'\x80\x81\x82')  # Invalid UTF-8
        
        with pytest.raises(StorageError, match="File encoding error"):
            storage.read_text("binary.txt")

    def test_write_text_success(self, temp_storage):
        """Test successful text writing."""
        storage, temp_dir = temp_storage
        test_content = "Hello, World!\nThis is a test file."
        
        storage.write_text("test.txt", test_content)
        
        test_file = Path(temp_dir) / "test.txt"
        assert test_file.exists()
        assert test_file.read_text(encoding='utf-8') == test_content

    def test_write_text_creates_directories(self, temp_storage):
        """Test writing creates parent directories."""
        storage, temp_dir = temp_storage
        test_content = "test content"
        
        storage.write_text("subdir/nested/test.txt", test_content)
        
        test_file = Path(temp_dir) / "subdir" / "nested" / "test.txt"
        assert test_file.exists()
        assert test_file.read_text(encoding='utf-8') == test_content

    def test_write_text_invalid_content(self, temp_storage):
        """Test writing non-string content raises StorageError."""
        storage, _ = temp_storage
        with pytest.raises(StorageError, match="Content must be a string"):
            storage.write_text("test.txt", 123)

    def test_write_text_atomic_operation(self, temp_storage):
        """Test that write operation is atomic."""
        storage, temp_dir = temp_storage
        test_file = Path(temp_dir) / "test.txt"
        test_file.write_text("original content")
        
        # Mock write_text to fail after creating temp file
        original_write = Path.write_text
        def mock_write_text(self, content, **kwargs):
            if self.name.endswith('.tmp'):
                original_write(self, content, **kwargs)
                raise OSError("Simulated write failure")
            return original_write(self, content, **kwargs)
        
        with patch.object(Path, 'write_text', mock_write_text):
            with pytest.raises(StorageError):
                storage.write_text("test.txt", "new content")
        
        # Original file should be unchanged
        assert test_file.read_text() == "original content"
        # Temp file should be cleaned up
        temp_files = list(Path(temp_dir).glob("*.tmp"))
        assert len(temp_files) == 0

    def test_delete_success(self, temp_storage):
        """Test successful file deletion."""
        storage, temp_dir = temp_storage
        test_file = Path(temp_dir) / "test.txt"
        test_file.write_text("test content")
        
        storage.delete("test.txt")
        assert not test_file.exists()

    def test_delete_nonexistent_file(self, temp_storage):
        """Test deleting non-existent file doesn't raise error."""
        storage, _ = temp_storage
        # Should not raise an exception
        storage.delete("nonexistent.txt")

    def test_delete_directory_not_file(self, temp_storage):
        """Test deleting directory raises StorageError."""
        storage, temp_dir = temp_storage
        test_dir = Path(temp_dir) / "testdir"
        test_dir.mkdir()
        
        with pytest.raises(StorageError, match="Path is not a file"):
            storage.delete("testdir")

    def test_list_files_success(self, temp_storage):
        """Test successful file listing."""
        storage, temp_dir = temp_storage
        
        # Create test files
        (Path(temp_dir) / "file1.txt").write_text("content1")
        (Path(temp_dir) / "file2.txt").write_text("content2")
        (Path(temp_dir) / "file3.json").write_text("content3")
        (Path(temp_dir) / "subdir").mkdir()
        
        files = storage.list_files(".")
        assert "file1.txt" in files
        assert "file2.txt" in files
        assert "file3.json" in files
        assert "subdir" not in files  # Directories should not be included
        assert len(files) == 3

    def test_list_files_with_pattern(self, temp_storage):
        """Test file listing with pattern."""
        storage, temp_dir = temp_storage
        
        # Create test files
        (Path(temp_dir) / "file1.txt").write_text("content1")
        (Path(temp_dir) / "file2.txt").write_text("content2")
        (Path(temp_dir) / "file3.json").write_text("content3")
        
        txt_files = storage.list_files(".", "*.txt")
        assert "file1.txt" in txt_files
        assert "file2.txt" in txt_files
        assert "file3.json" not in txt_files
        assert len(txt_files) == 2

    def test_list_files_nonexistent_directory(self, temp_storage):
        """Test listing files in non-existent directory."""
        storage, _ = temp_storage
        files = storage.list_files("nonexistent")
        assert files == []

    def test_list_files_not_directory(self, temp_storage):
        """Test listing files on a file path raises StorageError."""
        storage, temp_dir = temp_storage
        test_file = Path(temp_dir) / "test.txt"
        test_file.write_text("content")
        
        with pytest.raises(StorageError, match="Path is not a directory"):
            storage.list_files("test.txt")

    def test_create_directory_success(self, temp_storage):
        """Test successful directory creation."""
        storage, temp_dir = temp_storage
        
        storage.create_directory("new/nested/directory")
        
        new_dir = Path(temp_dir) / "new" / "nested" / "directory"
        assert new_dir.exists()
        assert new_dir.is_dir()

    def test_create_directory_already_exists(self, temp_storage):
        """Test creating existing directory doesn't raise error."""
        storage, temp_dir = temp_storage
        existing_dir = Path(temp_dir) / "existing"
        existing_dir.mkdir()
        
        # Should not raise an exception
        storage.create_directory("existing")
        assert existing_dir.exists()


class TestLocalStorageManager:
    """Test cases for LocalStorageManager class."""

    @pytest.fixture
    def temp_manager(self):
        """Create a temporary storage manager for testing."""
        with tempfile.TemporaryDirectory() as temp_dir:
            config = {
                "batch_size": 50,
                "enable_monitoring": True,
                "auto_backup": False,
                "compression_enabled": False
            }
            manager = LocalStorageManager(temp_dir, config)
            yield manager, temp_dir

    def test_initialization(self, temp_manager):
        """Test storage manager initialization."""
        manager, temp_dir = temp_manager
        assert manager.base_path == Path(temp_dir).resolve()
        assert isinstance(manager.file_storage, LocalFileStorage)
        assert manager.config["batch_size"] == 50
        assert manager.config["enable_monitoring"] is True

    def test_initialization_with_default_config(self):
        """Test storage manager initialization with default configuration."""
        with tempfile.TemporaryDirectory() as temp_dir:
            manager = LocalStorageManager(temp_dir)
            assert manager._batch_size == 100  # default
            assert manager._enable_monitoring is True  # default
            assert manager._auto_backup is False  # default

    def test_initialize_creates_directories(self, temp_manager):
        """Test that initialize() creates standard directory structure."""
        manager, temp_dir = temp_manager
        
        manager.initialize()
        
        expected_dirs = [
            "contracts",
            "templates",
            "templates/finance",
            "templates/healthcare",
            "templates/retail",
            "versions",
            "knowledge_base",
            "knowledge_base/documentation",
            "knowledge_base/examples",
            "knowledge_base/best_practices",
            "knowledge_base/schemas",
            "knowledge_base/templates",
            "knowledge_base/tutorials"
        ]
        
        for directory in expected_dirs:
            dir_path = Path(temp_dir) / directory
            assert dir_path.exists(), f"Directory {directory} was not created"
            assert dir_path.is_dir()

    def test_initialize_creates_config_file(self, temp_manager):
        """Test that initialize() creates configuration file."""
        manager, temp_dir = temp_manager
        
        manager.initialize()
        
        config_path = Path(temp_dir) / "config.json"
        assert config_path.exists()
        
        with open(config_path, 'r') as f:
            config_data = json.load(f)
        
        assert config_data["version"] == "1.0"
        assert "created_at" in config_data
        assert config_data["batch_size"] == 50

    def test_initialize_failure(self, temp_manager):
        """Test initialize() failure handling."""
        manager, _ = temp_manager
        
        with patch.object(manager.file_storage, 'create_directory', 
                         side_effect=StorageError("Permission denied")):
            with pytest.raises(StorageError, match="Failed to initialize storage system"):
                manager.initialize()

    def test_health_check_success(self, temp_manager):
        """Test successful health check."""
        manager, temp_dir = temp_manager
        manager.initialize()
        
        results = manager.health_check()
        
        assert results["overall_status"] == "healthy"
        assert results["base_path_exists"] is True
        assert results["base_path_writable"] is True
        assert results["directories_exist"]["contracts"] is True
        assert results["directories_exist"]["templates"] is True
        assert results["directories_exist"]["versions"] is True
        assert results["directories_exist"]["knowledge_base"] is True
        assert "timestamp" in results
        assert "disk_usage" in results
        assert "storage_components" in results

    def test_health_check_with_missing_directories(self, temp_manager):
        """Test health check with missing directories."""
        manager, _ = temp_manager
        # Don't call initialize() to leave directories missing
        
        results = manager.health_check()
        
        assert results["overall_status"] == "degraded"
        assert len(results["errors"]) > 0
        assert any("Missing directory" in error for error in results["errors"])

    def test_health_check_write_failure(self, temp_manager):
        """Test health check with write failure."""
        manager, temp_dir = temp_manager
        
        # Make directory read-only
        os.chmod(temp_dir, 0o444)
        
        try:
            results = manager.health_check()
            assert results["base_path_writable"] is False
            assert results["overall_status"] in ["degraded", "unhealthy"]
        finally:
            # Restore permissions for cleanup
            os.chmod(temp_dir, 0o755)

    def test_get_statistics(self, temp_manager):
        """Test storage statistics."""
        manager, temp_dir = temp_manager
        manager.initialize()
        
        # Create some test files
        (Path(temp_dir) / "contracts" / "test1.json").write_text("{}")
        (Path(temp_dir) / "contracts" / "test2.json").write_text("{}")
        (Path(temp_dir) / "templates" / "test.json").write_text("{}")
        
        stats = manager.get_statistics()
        
        assert stats["base_path"] == str(Path(temp_dir).resolve())
        assert stats["directories"]["contracts"]["file_count"] == 2
        assert stats["directories"]["templates"]["file_count"] == 1
        assert stats["total_files"] == 3
        assert "timestamp" in stats
        assert "uptime_seconds" in stats
        assert "operation_counts" in stats
        assert "storage_components" in stats

    def test_get_statistics_with_missing_directories(self, temp_manager):
        """Test statistics with missing directories."""
        manager, _ = temp_manager
        # Don't call initialize() to leave directories missing
        
        stats = manager.get_statistics()
        
        assert stats["directories"]["contracts"]["file_count"] == 0
        assert stats["directories"]["templates"]["file_count"] == 0
        assert stats["total_files"] == 0

    def test_validate_storage_success(self, temp_manager):
        """Test successful storage validation."""
        manager, _ = temp_manager
        manager.initialize()
        
        results = manager.validate_storage()
        
        assert results["overall_valid"] is True
        assert len(results["issues"]) == 0
        assert "component_validation" in results
        assert "timestamp" in results

    def test_validate_storage_with_issues(self, temp_manager):
        """Test storage validation with issues."""
        manager, temp_dir = temp_manager
        # Don't initialize to create issues
        
        results = manager.validate_storage()
        
        assert results["overall_valid"] is False
        assert len(results["issues"]) > 0
        assert any("Missing required directory" in issue for issue in results["issues"])

    def test_batch_save_datacontracts(self, temp_manager):
        """Test batch save operation for DataContracts."""
        manager, _ = temp_manager
        manager.initialize()
        
        # Mock contracts data
        contracts = [
            ("contract1", {"metadata": {"id": "contract1"}}),
            ("contract2", {"metadata": {"id": "contract2"}}),
        ]
        
        with patch.object(manager.datacontract_storage, 'save_datacontract') as mock_save:
            results = manager.batch_save_datacontracts(contracts)
        
        assert results["total_contracts"] == 2
        assert results["successful"] == 2
        assert results["failed"] == 0
        assert len(results["errors"]) == 0
        assert mock_save.call_count == 2

    def test_batch_save_datacontracts_with_failures(self, temp_manager):
        """Test batch save operation with some failures."""
        manager, _ = temp_manager
        manager.initialize()
        
        contracts = [
            ("contract1", {"metadata": {"id": "contract1"}}),
            ("contract2", {"metadata": {"id": "contract2"}}),
        ]
        
        with patch.object(manager.datacontract_storage, 'save_datacontract') as mock_save:
            mock_save.side_effect = [None, StorageError("Save failed")]
            results = manager.batch_save_datacontracts(contracts)
        
        assert results["total_contracts"] == 2
        assert results["successful"] == 1
        assert results["failed"] == 1
        assert len(results["errors"]) == 1

    def test_batch_delete_files(self, temp_manager):
        """Test batch delete operation."""
        manager, temp_dir = temp_manager
        manager.initialize()
        
        # Create test files
        test_files = ["test1.txt", "test2.txt", "test3.txt"]
        for filename in test_files:
            (Path(temp_dir) / filename).write_text("test content")
        
        results = manager.batch_delete_files(test_files)
        
        assert results["total_files"] == 3
        assert results["successful"] == 3
        assert results["failed"] == 0
        assert len(results["errors"]) == 0
        
        # Verify files are deleted
        for filename in test_files:
            assert not (Path(temp_dir) / filename).exists()

    def test_batch_delete_files_with_failures(self, temp_manager):
        """Test batch delete operation with failures."""
        manager, _ = temp_manager
        manager.initialize()
        
        file_paths = ["nonexistent1.txt", "nonexistent2.txt"]
        
        with patch.object(manager.file_storage, 'delete') as mock_delete:
            mock_delete.side_effect = [None, StorageError("Delete failed")]
            results = manager.batch_delete_files(file_paths)
        
        assert results["total_files"] == 2
        assert results["successful"] == 1
        assert results["failed"] == 1
        assert len(results["errors"]) == 1

    def test_backup_storage(self, temp_manager):
        """Test storage backup operation."""
        manager, temp_dir = temp_manager
        manager.initialize()
        
        # Create some test data
        (Path(temp_dir) / "contracts" / "test.json").write_text("{}")
        (Path(temp_dir) / "templates" / "test.json").write_text("{}")
        
        results = manager.backup_storage("test_backup")
        
        assert results["successful"] is True
        assert results["files_copied"] > 0
        assert len(results["errors"]) == 0
        
        # Verify backup directory exists
        backup_path = Path(temp_dir).parent / "test_backup"
        assert backup_path.exists()
        assert (backup_path / "contracts").exists()
        assert (backup_path / "templates").exists()

    def test_cleanup_old_versions(self, temp_manager):
        """Test cleanup of old versions."""
        manager, _ = temp_manager
        manager.initialize()
        
        # Mock contracts and versions
        mock_contracts = [{"id": "contract1"}, {"id": "contract2"}]
        mock_versions = [
            {"version_id": "v1", "created_at": "2023-01-01"},
            {"version_id": "v2", "created_at": "2023-01-02"},
            {"version_id": "v3", "created_at": "2023-01-03"},
        ]
        
        with patch.object(manager.datacontract_storage, 'list_datacontracts', return_value=mock_contracts):
            with patch.object(manager.version_storage, 'list_versions', return_value=mock_versions):
                results = manager.cleanup_old_versions(keep_versions=2)
        
        assert results["contracts_processed"] == 2
        # Note: Actual deletion would depend on version storage implementation

    def test_get_monitoring_data(self, temp_manager):
        """Test monitoring data retrieval."""
        manager, _ = temp_manager
        manager.initialize()
        
        # Simulate some operations
        manager._operation_counts["read"] = 10
        manager._operation_counts["write"] = 5
        
        monitoring_data = manager.get_monitoring_data()
        
        assert "timestamp" in monitoring_data
        assert "uptime_seconds" in monitoring_data
        assert monitoring_data["operation_counts"]["read"] == 10
        assert monitoring_data["operation_counts"]["write"] == 5
        assert "configuration" in monitoring_data
        assert "performance_metrics" in monitoring_data

    def test_update_configuration(self, temp_manager):
        """Test configuration update."""
        manager, temp_dir = temp_manager
        manager.initialize()
        
        new_config = {
            "batch_size": 200,
            "enable_monitoring": False,
            "new_setting": "test_value"
        }
        
        manager.update_configuration(new_config)
        
        assert manager.config["batch_size"] == 200
        assert manager.config["enable_monitoring"] is False
        assert manager.config["new_setting"] == "test_value"
        assert manager._batch_size == 200
        assert manager._enable_monitoring is False
        
        # Verify configuration file is updated
        config_path = Path(temp_dir) / "config.json"
        with open(config_path, 'r') as f:
            saved_config = json.load(f)
        
        assert saved_config["batch_size"] == 200
        assert saved_config["new_setting"] == "test_value"
        assert "updated_at" in saved_config

    def test_update_configuration_failure(self, temp_manager):
        """Test configuration update failure."""
        manager, _ = temp_manager
        manager.initialize()
        
        with patch.object(manager.file_storage, 'write_text', side_effect=StorageError("Write failed")):
            with pytest.raises(StorageError, match="Failed to update configuration"):
                manager.update_configuration({"test": "value"})

    def test_storage_component_properties(self, temp_manager):
        """Test lazy loading of storage components."""
        manager, _ = temp_manager
        
        # Components should be None initially
        assert manager._datacontract_storage is None
        assert manager._template_storage is None
        assert manager._version_storage is None
        assert manager._knowledge_base_storage is None
        
        # Accessing properties should create instances
        datacontract_storage = manager.datacontract_storage
        template_storage = manager.template_storage
        version_storage = manager.version_storage
        knowledge_base_storage = manager.knowledge_base_storage
        
        assert datacontract_storage is not None
        assert template_storage is not None
        assert version_storage is not None
        assert knowledge_base_storage is not None
        
        # Subsequent access should return same instances
        assert manager.datacontract_storage is datacontract_storage
        assert manager.template_storage is template_storage
        assert manager.version_storage is version_storage
        assert manager.knowledge_base_storage is knowledge_base_storage