"""
Comprehensive initialization system for ODCS Agent storage.

Provides initialization scripts, data validation, integrity checks, and migration utilities
for setting up and maintaining the storage system with sample data.
"""

import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, List, Optional, Tuple
import shutil

from .local import LocalStorageManager
from .sample_data import (
    initialize_sample_data_with_validation,
    validate_sample_data_integrity,
    migrate_sample_data
)

logger = logging.getLogger(__name__)


class StorageInitializer:
    """
    Comprehensive storage initialization and management system.
    
    Handles initialization, validation, migration, and maintenance of the storage system
    with proper error handling, logging, and recovery mechanisms.
    """
    
    def __init__(self, base_path: str = "./data", config: Optional[Dict[str, Any]] = None):
        """
        Initialize the storage initializer.
        
        Args:
            base_path: Base directory for storage
            config: Optional configuration dictionary
        """
        self.base_path = Path(base_path).resolve()
        self.config = config or {}
        self.storage_manager = None
        
        # Configuration with defaults
        self.auto_backup = self.config.get("auto_backup", True)
        self.validation_enabled = self.config.get("validation_enabled", True)
        self.migration_enabled = self.config.get("migration_enabled", True)
        self.sam