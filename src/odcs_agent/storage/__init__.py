"""
ODCS Agent Storage Module.

Provides storage interfaces and implementations for DataContracts, templates,
version history, and knowledge base management.
"""

from .base import (
    BaseStorage,
    DataContractStorage,
    TemplateStorage,
    VersionStorage,
    KnowledgeBaseStorage,
    StorageError,
    DataContractNotFoundError,
    TemplateNotFoundError,
    VersionNotFoundError,
    serialize_datacontract,
    deserialize_datacontract,
    generate_contract_id,
    generate_version_id
)

from .local import (
    LocalFileStorage,
    LocalStorageManager
)

from .local_impl import (
    LocalDataContractStorage
)

from .template_storage import (
    LocalTemplateStorage
)

from .version_storage import (
    LocalVersionStorage
)

# Default storage manager instance
_default_storage_manager = None


def get_storage_manager(base_path: str = "./data"):
    """
    Get the default storage manager instance.
    
    Args:
        base_path: Base path for storage (default: "./data")
        
    Returns:
        LocalStorageManager instance
    """
    global _default_storage_manager
    
    if _default_storage_manager is None:
        _default_storage_manager = LocalStorageManager(base_path)
    
    return _default_storage_manager


def initialize_storage(base_path: str = "./data"):
    """
    Initialize storage system with default directories and sample data.
    
    Args:
        base_path: Base path for storage
        
    Returns:
        Initialized LocalStorageManager
    """
    storage_manager = LocalStorageManager(base_path)
    
    # Create default directory structure
    storage_manager.file_storage.create_directory("contracts")
    storage_manager.file_storage.create_directory("templates")
    storage_manager.file_storage.create_directory("versions")
    storage_manager.file_storage.create_directory("knowledge_base")
    
    return storage_manager


__all__ = [
    # Base classes and interfaces
    "BaseStorage",
    "DataContractStorage", 
    "TemplateStorage",
    "VersionStorage",
    "KnowledgeBaseStorage",
    
    # Exceptions
    "StorageError",
    "DataContractNotFoundError",
    "TemplateNotFoundError", 
    "VersionNotFoundError",
    
    # Utility functions
    "serialize_datacontract",
    "deserialize_datacontract",
    "generate_contract_id",
    "generate_version_id",
    
    # Local implementations
    "LocalFileStorage",
    "LocalStorageManager",
    "LocalDataContractStorage",
    "LocalTemplateStorage",
    "LocalVersionStorage",
    
    # Factory functions
    "get_storage_manager",
    "initialize_storage"
]