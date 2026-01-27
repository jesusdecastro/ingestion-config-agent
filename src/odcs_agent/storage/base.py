"""
Base storage interfaces and abstract classes.

Defines the common interface for storage operations that can be implemented
for different backends (local filesystem, S3, etc.).
"""

from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional, Union
from pathlib import Path
import json
import yaml
from datetime import datetime

from ..models.odcs_models import DataContract
from ..models.system_models import Template, SearchResult


class StorageError(Exception):
    """Base exception for storage operations."""
    pass


class DataContractNotFoundError(StorageError):
    """Raised when a DataContract is not found."""
    pass


class TemplateNotFoundError(StorageError):
    """Raised when a template is not found."""
    pass


class VersionNotFoundError(StorageError):
    """Raised when a specific version is not found."""
    pass


class DocumentNotFoundError(StorageError):
    """Raised when a knowledge base document is not found."""
    pass


class BaseStorage(ABC):
    """Abstract base class for storage backends."""

    @abstractmethod
    def exists(self, path: str) -> bool:
        """Check if a file exists at the given path."""
        pass

    @abstractmethod
    def read_text(self, path: str) -> str:
        """Read text content from a file."""
        pass

    @abstractmethod
    def write_text(self, path: str, content: str) -> None:
        """Write text content to a file."""
        pass

    @abstractmethod
    def delete(self, path: str) -> None:
        """Delete a file."""
        pass

    @abstractmethod
    def list_files(self, path: str, pattern: str = "*") -> List[str]:
        """List files in a directory matching the pattern."""
        pass

    @abstractmethod
    def create_directory(self, path: str) -> None:
        """Create a directory."""
        pass


class DataContractStorage(ABC):
    """Abstract interface for DataContract storage operations."""

    @abstractmethod
    def save_datacontract(
        self, 
        contract: DataContract, 
        contract_id: str, 
        format: str = "json"
    ) -> str:
        """
        Save a DataContract.
        
        Args:
            contract: The DataContract to save
            contract_id: Unique identifier for the contract
            format: Output format ('json' or 'yaml')
            
        Returns:
            Path where the contract was saved
        """
        pass

    @abstractmethod
    def load_datacontract(self, contract_id: str) -> DataContract:
        """
        Load a DataContract by ID.
        
        Args:
            contract_id: Unique identifier for the contract
            
        Returns:
            The loaded DataContract
            
        Raises:
            DataContractNotFoundError: If contract not found
        """
        pass

    @abstractmethod
    def list_datacontracts(self) -> List[Dict[str, Any]]:
        """
        List all available DataContracts.
        
        Returns:
            List of contract metadata dictionaries
        """
        pass

    @abstractmethod
    def delete_datacontract(self, contract_id: str) -> None:
        """
        Delete a DataContract.
        
        Args:
            contract_id: Unique identifier for the contract
            
        Raises:
            DataContractNotFoundError: If contract not found
        """
        pass

    @abstractmethod
    def export_datacontract(
        self, 
        contract_id: str, 
        format: str = "json"
    ) -> bytes:
        """
        Export a DataContract in the specified format.
        
        Args:
            contract_id: Unique identifier for the contract
            format: Export format ('json' or 'yaml')
            
        Returns:
            Serialized contract data as bytes
        """
        pass

    @abstractmethod
    def import_datacontract(
        self, 
        data: Union[str, bytes], 
        contract_id: Optional[str] = None,
        merge: bool = False
    ) -> str:
        """
        Import a DataContract from serialized data.
        
        Args:
            data: Serialized contract data
            contract_id: Optional contract ID (auto-generated if None)
            merge: Whether to merge with existing contract
            
        Returns:
            The contract ID of the imported contract
        """
        pass


class TemplateStorage(ABC):
    """Abstract interface for template storage operations."""

    @abstractmethod
    def save_template(self, template: Template) -> str:
        """
        Save a template.
        
        Args:
            template: The template to save
            
        Returns:
            Template ID
        """
        pass

    @abstractmethod
    def load_template(self, template_id: str) -> Template:
        """
        Load a template by ID.
        
        Args:
            template_id: Unique identifier for the template
            
        Returns:
            The loaded template
            
        Raises:
            TemplateNotFoundError: If template not found
        """
        pass

    @abstractmethod
    def list_templates(
        self, 
        category: Optional[str] = None,
        industry: Optional[str] = None
    ) -> List[Template]:
        """
        List templates with optional filtering.
        
        Args:
            category: Optional category filter
            industry: Optional industry filter
            
        Returns:
            List of matching templates
        """
        pass

    @abstractmethod
    def search_templates(self, query: str) -> List[SearchResult]:
        """
        Search templates by query.
        
        Args:
            query: Search query string
            
        Returns:
            List of search results
        """
        pass

    @abstractmethod
    def delete_template(self, template_id: str) -> None:
        """
        Delete a template.
        
        Args:
            template_id: Unique identifier for the template
            
        Raises:
            TemplateNotFoundError: If template not found
        """
        pass


class VersionStorage(ABC):
    """Abstract interface for version history operations."""

    @abstractmethod
    def save_version(
        self, 
        contract_id: str, 
        contract: DataContract,
        version_note: Optional[str] = None
    ) -> str:
        """
        Save a version of a DataContract.
        
        Args:
            contract_id: Contract identifier
            contract: The contract data
            version_note: Optional note about this version
            
        Returns:
            Version identifier
        """
        pass

    @abstractmethod
    def list_versions(self, contract_id: str) -> List[Dict[str, Any]]:
        """
        List all versions of a contract.
        
        Args:
            contract_id: Contract identifier
            
        Returns:
            List of version metadata
        """
        pass

    @abstractmethod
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
        """
        pass

    @abstractmethod
    def rollback_to_version(self, contract_id: str, version_id: str) -> None:
        """
        Rollback a contract to a specific version.
        
        Args:
            contract_id: Contract identifier
            version_id: Version identifier to rollback to
            
        Raises:
            VersionNotFoundError: If version not found
        """
        pass


class KnowledgeBaseStorage(ABC):
    """Abstract interface for knowledge base storage operations."""

    @abstractmethod
    def save_document(
        self, 
        document_id: str, 
        content: str, 
        metadata: Dict[str, Any]
    ) -> None:
        """
        Save a document to the knowledge base.
        
        Args:
            document_id: Unique document identifier
            content: Document content
            metadata: Document metadata
        """
        pass

    @abstractmethod
    def load_document(self, document_id: str) -> Dict[str, Any]:
        """
        Load a document from the knowledge base.
        
        Args:
            document_id: Document identifier
            
        Returns:
            Document data with content and metadata
        """
        pass

    @abstractmethod
    def list_documents(self) -> List[Dict[str, Any]]:
        """
        List all documents in the knowledge base.
        
        Returns:
            List of document metadata
        """
        pass

    @abstractmethod
    def delete_document(self, document_id: str) -> None:
        """
        Delete a document from the knowledge base.
        
        Args:
            document_id: Document identifier
        """
        pass

    @abstractmethod
    def update_document(
        self, 
        document_id: str, 
        content: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> None:
        """
        Update a document in the knowledge base.
        
        Args:
            document_id: Document identifier
            content: New content (if provided)
            metadata: New metadata (if provided)
        """
        pass


def serialize_datacontract(contract: DataContract, format: str) -> str:
    """
    Serialize a DataContract to string format.
    
    Args:
        contract: The DataContract to serialize
        format: Output format ('json' or 'yaml')
        
    Returns:
        Serialized contract as string
        
    Raises:
        ValueError: If format is not supported
    """
    contract_dict = contract.model_dump()
    
    if format.lower() == "json":
        return json.dumps(contract_dict, indent=2, default=str)
    elif format.lower() == "yaml":
        return yaml.dump(contract_dict, default_flow_style=False, sort_keys=False)
    else:
        raise ValueError(f"Unsupported format: {format}")


def deserialize_datacontract(data: str, format: Optional[str] = None) -> DataContract:
    """
    Deserialize a DataContract from string format.
    
    Args:
        data: Serialized contract data
        format: Input format ('json' or 'yaml'), auto-detected if None
        
    Returns:
        Deserialized DataContract
        
    Raises:
        ValueError: If data cannot be parsed
    """
    # Auto-detect format if not specified
    if format is None:
        data_stripped = data.strip()
        if data_stripped.startswith('{'):
            format = "json"
        else:
            format = "yaml"
    
    try:
        if format.lower() == "json":
            contract_dict = json.loads(data)
        elif format.lower() == "yaml":
            contract_dict = yaml.safe_load(data)
        else:
            raise ValueError(f"Unsupported format: {format}")
            
        return DataContract(**contract_dict)
    except Exception as e:
        raise ValueError(f"Failed to parse DataContract: {e}")


def generate_contract_id(contract: DataContract) -> str:
    """
    Generate a unique contract ID from contract metadata.
    
    Args:
        contract: The DataContract
        
    Returns:
        Generated contract ID
    """
    # Use the contract's own ID if available, otherwise generate one
    if hasattr(contract.metadata, 'id') and contract.metadata.id:
        return contract.metadata.id
    
    # Generate ID from owner and timestamp
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    owner_clean = contract.metadata.owner.replace(" ", "_").replace("@", "_at_")
    return f"{owner_clean}_{timestamp}"


def generate_version_id() -> str:
    """
    Generate a unique version ID.
    
    Returns:
        Generated version ID
    """
    return datetime.now().strftime("%Y%m%d_%H%M%S_%f")