"""
Local filesystem storage implementation.

Provides a robust local file storage backend that implements the BaseStorage interface
with proper path validation, error handling, and support for both absolute and relative paths.
"""

import os
from pathlib import Path
from typing import List
import logging

from .base import BaseStorage, StorageError

# Set up logging
logger = logging.getLogger(__name__)


class LocalFileStorage(BaseStorage):
    """
    Local filesystem storage backend.
    
    Implements the BaseStorage interface for local file operations with:
    - Path validation and sanitization
    - Support for both absolute and relative paths
    - Comprehensive error handling
    - Atomic operations where possible
    - Proper encoding handling
    """

    def __init__(self, base_path: str = "./data"):
        """
        Initialize the local file storage.
        
        Args:
            base_path: Base directory for storage operations. Can be absolute or relative.
        
        Raises:
            StorageError: If base path cannot be created or accessed
        """
        try:
            self.base_path = Path(base_path).resolve()
            self.base_path.mkdir(parents=True, exist_ok=True)
            
            # Verify we can write to the directory
            test_file = self.base_path / ".storage_test"
            test_file.write_text("test", encoding='utf-8')
            test_file.unlink()
            
            logger.info("LocalFileStorage initialized with base path: %s", self.base_path)
        except Exception as exc:
            raise StorageError(f"Failed to initialize storage at {base_path}: {exc}") from exc

    def _resolve_path(self, path: str) -> Path:
        """
        Resolve and validate a path for storage operations.
        
        Args:
            path: Path to resolve (can be absolute or relative)
            
        Returns:
            Resolved Path object
            
        Raises:
            StorageError: If path is invalid or unsafe
        """
        if not path or not isinstance(path, str):
            raise StorageError("Path must be a non-empty string")
        
        # Clean the path to prevent directory traversal attacks
        clean_path = os.path.normpath(path).replace('\\', '/')
        
        # Check for dangerous path components
        if '..' in clean_path.split('/') or clean_path.startswith('/'):
            # For absolute paths, use them directly if they're safe
            if os.path.isabs(path):
                resolved_path = Path(path).resolve()
                # Ensure absolute paths don't escape system boundaries
                try:
                    resolved_path.relative_to(Path.cwd().root)
                except ValueError as exc:
                    raise StorageError(f"Unsafe absolute path: {path}") from exc
                return resolved_path
            raise StorageError(f"Unsafe relative path: {path}")
        
        # For relative paths, resolve against base_path
        if os.path.isabs(path):
            return Path(path).resolve()
        return (self.base_path / clean_path).resolve()

    def exists(self, path: str) -> bool:
        """
        Check if a file exists at the given path.
        
        Args:
            path: Path to check (absolute or relative)
            
        Returns:
            True if file exists, False otherwise
            
        Raises:
            StorageError: If path is invalid
        """
        try:
            resolved_path = self._resolve_path(path)
            return resolved_path.exists() and resolved_path.is_file()
        except StorageError:
            raise
        except Exception as exc:
            raise StorageError(f"Failed to check existence of {path}: {exc}") from exc

    def read_text(self, path: str) -> str:
        """
        Read text content from a file.
        
        Args:
            path: Path to file (absolute or relative)
            
        Returns:
            File content as string
            
        Raises:
            StorageError: If file cannot be read or doesn't exist
        """
        try:
            resolved_path = self._resolve_path(path)
            
            if not resolved_path.exists():
                raise StorageError(f"File not found: {path}")
            
            if not resolved_path.is_file():
                raise StorageError(f"Path is not a file: {path}")
            
            content = resolved_path.read_text(encoding='utf-8')
            logger.debug("Read %d characters from %s", len(content), path)
            return content
            
        except StorageError:
            raise
        except UnicodeDecodeError as exc:
            raise StorageError(f"File encoding error in {path}: {exc}") from exc
        except PermissionError as exc:
            raise StorageError(f"Permission denied reading {path}: {exc}") from exc
        except Exception as exc:
            raise StorageError(f"Failed to read file {path}: {exc}") from exc

    def write_text(self, path: str, content: str) -> None:
        """
        Write text content to a file.
        
        Args:
            path: Path to file (absolute or relative)
            content: Content to write
            
        Raises:
            StorageError: If file cannot be written
        """
        if not isinstance(content, str):
            raise StorageError("Content must be a string")
        
        try:
            resolved_path = self._resolve_path(path)
            
            # Create parent directories if they don't exist
            resolved_path.parent.mkdir(parents=True, exist_ok=True)
            
            # Write content atomically by writing to temp file first
            temp_path = resolved_path.with_suffix(resolved_path.suffix + '.tmp')
            try:
                temp_path.write_text(content, encoding='utf-8')
                temp_path.replace(resolved_path)
                logger.debug("Wrote %d characters to %s", len(content), path)
            except Exception:
                # Clean up temp file if it exists
                if temp_path.exists():
                    temp_path.unlink()
                raise
                
        except StorageError:
            raise
        except PermissionError as exc:
            raise StorageError(f"Permission denied writing to {path}: {exc}") from exc
        except OSError as exc:
            raise StorageError(f"OS error writing to {path}: {exc}") from exc
        except Exception as exc:
            raise StorageError(f"Failed to write file {path}: {exc}") from exc

    def delete(self, path: str) -> None:
        """
        Delete a file.
        
        Args:
            path: Path to file (absolute or relative)
            
        Raises:
            StorageError: If file cannot be deleted
        """
        try:
            resolved_path = self._resolve_path(path)
            
            if not resolved_path.exists():
                logger.debug("File %s does not exist, nothing to delete", path)
                return
            
            if not resolved_path.is_file():
                raise StorageError(f"Path is not a file: {path}")
            
            resolved_path.unlink()
            logger.debug("Deleted file %s", path)
            
        except StorageError:
            raise
        except PermissionError as exc:
            raise StorageError(f"Permission denied deleting {path}: {exc}") from exc
        except Exception as exc:
            raise StorageError(f"Failed to delete file {path}: {exc}") from exc

    def list_files(self, path: str, pattern: str = "*") -> List[str]:
        """
        List files in a directory matching the pattern.
        
        Args:
            path: Directory path (absolute or relative)
            pattern: Glob pattern for matching files
            
        Returns:
            List of file paths relative to the base path (for relative input paths)
            or absolute paths (for absolute input paths)
            
        Raises:
            StorageError: If directory cannot be accessed
        """
        if not pattern:
            pattern = "*"
        
        try:
            resolved_path = self._resolve_path(path)
            
            if not resolved_path.exists():
                logger.debug("Directory %s does not exist, returning empty list", path)
                return []
            
            if not resolved_path.is_dir():
                raise StorageError(f"Path is not a directory: {path}")
            
            files = []
            for file_path in resolved_path.glob(pattern):
                if file_path.is_file():
                    # Return paths in the same format as input (relative vs absolute)
                    if os.path.isabs(path):
                        files.append(str(file_path))
                    else:
                        try:
                            rel_path = file_path.relative_to(self.base_path)
                            files.append(str(rel_path))
                        except ValueError:
                            # If file is outside base_path, use absolute path
                            files.append(str(file_path))
            
            result = sorted(files)
            logger.debug("Listed %d files in %s with pattern %s", len(result), path, pattern)
            return result
            
        except StorageError:
            raise
        except PermissionError as exc:
            raise StorageError(f"Permission denied listing {path}: {exc}") from exc
        except Exception as exc:
            raise StorageError(f"Failed to list files in {path}: {exc}") from exc

    def create_directory(self, path: str) -> None:
        """
        Create a directory and any necessary parent directories.
        
        Args:
            path: Directory path (absolute or relative)
            
        Raises:
            StorageError: If directory cannot be created
        """
        try:
            resolved_path = self._resolve_path(path)
            resolved_path.mkdir(parents=True, exist_ok=True)
            logger.debug("Created directory %s", path)
            
        except StorageError:
            raise
        except PermissionError as exc:
            raise StorageError(f"Permission denied creating directory {path}: {exc}") from exc
        except Exception as exc:
            raise StorageError(f"Failed to create directory {path}: {exc}") from exc


class LocalStorageManager:
    """
    Unified storage manager for local development.
    
    Coordinates all storage components and provides a single entry point
    for storage operations during local development.
    """
    
    def __init__(self, base_path: str = "./data"):
        """
        Initialize the storage manager.
        
        Args:
            base_path: Base directory for all storage operations
        """
        self.base_path = Path(base_path).resolve()
        self.file_storage = LocalFileStorage(str(self.base_path))
        logger.info("LocalStorageManager initialized with base path: %s", self.base_path)

    def initialize(self) -> None:
        """
        Initialize the storage system by creating necessary directories.
        
        Raises:
            StorageError: If initialization fails
        """
        try:
            # Create standard directory structure
            directories = [
                "contracts",
                "templates",
                "templates/finance",
                "templates/healthcare",
                "templates/retail",
                "versions",
                "knowledge_base",
                "knowledge_base/documentation",
                "knowledge_base/examples"
            ]
            
            for directory in directories:
                self.file_storage.create_directory(directory)
            
            logger.info("Storage system initialized successfully")
            
        except Exception as exc:
            raise StorageError(f"Failed to initialize storage system: {exc}") from exc

    def health_check(self) -> dict:
        """
        Perform a health check on the storage system.
        
        Returns:
            Dictionary with health check results
        """
        results = {
            "base_path_exists": self.base_path.exists(),
            "base_path_writable": False,
            "directories_exist": {},
        }
        
        try:
            # Test write access
            test_file = self.base_path / ".health_check"
            test_file.write_text("test", encoding='utf-8')
            test_file.unlink()
            results["base_path_writable"] = True
        except Exception:
            pass
        
        # Check standard directories
        directories = ["contracts", "templates", "versions", "knowledge_base"]
        for directory in directories:
            dir_path = self.base_path / directory
            results["directories_exist"][directory] = dir_path.exists()
        
        return results

    def get_statistics(self) -> dict:
        """
        Get storage statistics.
        
        Returns:
            Dictionary with storage statistics
        """
        stats = {
            "base_path": str(self.base_path),
            "total_files": 0,
            "directories": {},
        }
        
        try:
            directories = ["contracts", "templates", "versions", "knowledge_base"]
            for directory in directories:
                try:
                    files = self.file_storage.list_files(directory)
                    stats["directories"][directory] = len(files)
                    stats["total_files"] += len(files)
                except StorageError:
                    stats["directories"][directory] = 0
        except Exception:
            pass
        
        return stats


__all__ = [
    "LocalFileStorage",
    "LocalStorageManager"
]
