"""
State management for ODCS Agent Guide Streamlit application.

Handles persistence and restoration of application state across sessions
with encryption support and comprehensive error handling.
"""

import json
import streamlit as st
from pathlib import Path
from typing import Dict, Any, Optional
from datetime import datetime
import logging
import hashlib
import base64
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
import os

from ..config import get_config

logger = logging.getLogger(__name__)


class StateManager:
    """Manages application state persistence and restoration with encryption."""

    def __init__(self):
        """Initialize the state manager."""
        self.config = get_config()
        self.state_file = self.config.data_dir / "app_state.json"
        self.encrypted_state_file = self.config.data_dir / "app_state.enc"
        self.auto_save_enabled = True
        self.encryption_enabled = getattr(self.config, 'enable_encryption', True)
        self._cipher_suite = None
        
        # Initialize encryption if enabled
        if self.encryption_enabled:
            self._initialize_encryption()

    def _initialize_encryption(self) -> None:
        """Initialize encryption cipher suite."""
        try:
            # Use a key derived from system info for basic encryption
            # In production, this should use proper key management
            key_material = os.environ.get('ODCS_ENCRYPTION_KEY', 'default-key-material')
            password = key_material.encode()
            salt = b'odcs_agent_salt'  # In production, use random salt per user
            
            kdf = PBKDF2HMAC(
                algorithm=hashes.SHA256(),
                length=32,
                salt=salt,
                iterations=100000,
            )
            key = base64.urlsafe_b64encode(kdf.derive(password))
            self._cipher_suite = Fernet(key)
            
        except Exception as e:
            logger.warning(f"Failed to initialize encryption: {e}")
            self.encryption_enabled = False

    def _encrypt_data(self, data: str) -> bytes:
        """Encrypt string data."""
        if not self.encryption_enabled or not self._cipher_suite:
            return data.encode()
        
        try:
            return self._cipher_suite.encrypt(data.encode())
        except Exception as e:
            logger.error(f"Encryption failed: {e}")
            return data.encode()

    def _decrypt_data(self, encrypted_data: bytes) -> str:
        """Decrypt data to string."""
        if not self.encryption_enabled or not self._cipher_suite:
            return encrypted_data.decode()
        
        try:
            return self._cipher_suite.decrypt(encrypted_data).decode()
        except Exception as e:
            logger.error(f"Decryption failed: {e}")
            # Fallback to unencrypted data
            try:
                return encrypted_data.decode()
            except UnicodeDecodeError:
                logger.error("Failed to decode data as unencrypted")
                return "{}"

    def save_state(self) -> bool:
        """Save current Streamlit session state to persistent storage.
        
        :returns: True if save was successful, False otherwise
        """
        try:
            # Extract relevant state data
            state_data = {
                "timestamp": datetime.now().isoformat(),
                "experience_level": getattr(st.session_state, "experience_level", None),
                "current_section": getattr(st.session_state, "current_section", None),
                "datacontract": getattr(st.session_state, "datacontract", {}),
                "completed_sections": getattr(st.session_state, "completed_sections", []),
                "show_welcome": getattr(st.session_state, "show_welcome", True),
                "navigation_history": getattr(st.session_state, "navigation_history", []),
                "validation_cache": getattr(st.session_state, "validation_cache", {}),
                "user_preferences": getattr(st.session_state, "user_preferences", {})
            }
            
            # Ensure data directory exists
            self.state_file.parent.mkdir(parents=True, exist_ok=True)
            
            # Serialize state data
            json_data = json.dumps(state_data, indent=2, default=str)
            
            if self.encryption_enabled:
                # Save encrypted state
                encrypted_data = self._encrypt_data(json_data)
                with open(self.encrypted_state_file, "wb") as f:
                    f.write(encrypted_data)
            else:
                # Save unencrypted state
                with open(self.state_file, "w", encoding="utf-8") as f:
                    f.write(json_data)
            
            logger.info("State saved successfully")
            return True
            
        except Exception as e:
            logger.error(f"Failed to save state: {e}")
            if hasattr(st, 'error'):
                st.error(f"Failed to save state: {str(e)}")
            return False

    def load_state(self) -> bool:
        """Load application state from persistent storage.
        
        :returns: True if load was successful, False otherwise
        """
        try:
            state_data = None
            
            # Try to load encrypted state first
            if self.encryption_enabled and self.encrypted_state_file.exists():
                try:
                    with open(self.encrypted_state_file, "rb") as f:
                        encrypted_data = f.read()
                    
                    json_data = self._decrypt_data(encrypted_data)
                    state_data = json.loads(json_data)
                    logger.info("Loaded encrypted state successfully")
                    
                except Exception as e:
                    logger.warning(f"Failed to load encrypted state: {e}")
                    # Fall back to unencrypted state
            
            # Try to load unencrypted state if encrypted failed or not available
            if state_data is None and self.state_file.exists():
                with open(self.state_file, "r", encoding="utf-8") as f:
                    state_data = json.load(f)
                logger.info("Loaded unencrypted state successfully")
            
            if state_data is None:
                logger.info("No existing state found")
                return False
            
            # Restore state to Streamlit session with validation
            self._restore_session_state(state_data)
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to load state: {e}")
            if hasattr(st, 'error'):
                st.error(f"Failed to load state: {str(e)}")
            return False

    def _restore_session_state(self, state_data: Dict[str, Any]) -> None:
        """Restore session state from loaded data with validation."""
        # Validate and restore experience level
        if "experience_level" in state_data and state_data["experience_level"]:
            from ..models.system_models import ExperienceLevel
            try:
                level = ExperienceLevel(state_data["experience_level"])
                st.session_state.experience_level = level
            except ValueError:
                logger.warning(f"Invalid experience level: {state_data['experience_level']}")
        
        # Restore other state with defaults
        safe_keys = [
            "current_section", "datacontract", "completed_sections",
            "show_welcome", "navigation_history", "validation_cache",
            "user_preferences"
        ]
        
        for key in safe_keys:
            if key in state_data:
                setattr(st.session_state, key, state_data[key])
        
        # Ensure completed_sections is a list
        if not isinstance(getattr(st.session_state, "completed_sections", []), list):
            st.session_state.completed_sections = []
        
        # Ensure datacontract is a dict
        if not isinstance(getattr(st.session_state, "datacontract", {}), dict):
            st.session_state.datacontract = {}

    def clear_state(self) -> bool:
        """
        Clear all persistent state.
        
        Returns:
            True if clear was successful, False otherwise
        """
        try:
            if self.state_file.exists():
                self.state_file.unlink()
            
            # Clear session state
            keys_to_clear = [
                "experience_level",
                "current_section", 
                "datacontract",
                "completed_sections",
                "show_welcome",
                "navigation_history"
            ]
            
            for key in keys_to_clear:
                if key in st.session_state:
                    del st.session_state[key]
            
            return True
            
        except Exception as e:
            st.error(f"Failed to clear state: {str(e)}")
            return False

    def export_datacontract(self, format_type: str = "json") -> Optional[str]:
        """
        Export the current DataContract to a string.
        
        Args:
            format_type: Export format ("json" or "yaml")
            
        Returns:
            Serialized DataContract or None if error
        """
        try:
            datacontract = getattr(st.session_state, "datacontract", {})
            
            if not datacontract:
                return None
            
            if format_type.lower() == "json":
                return json.dumps(datacontract, indent=2)
            elif format_type.lower() == "yaml":
                import yaml
                return yaml.dump(datacontract, default_flow_style=False)
            else:
                raise ValueError(f"Unsupported format: {format_type}")
                
        except Exception as e:
            st.error(f"Failed to export DataContract: {str(e)}")
            return None

    def import_datacontract(self, content: str, format_type: str = "json") -> bool:
        """
        Import a DataContract from string content.
        
        Args:
            content: Serialized DataContract content
            format_type: Content format ("json" or "yaml")
            
        Returns:
            True if import was successful, False otherwise
        """
        try:
            if format_type.lower() == "json":
                datacontract = json.loads(content)
            elif format_type.lower() == "yaml":
                import yaml
                datacontract = yaml.safe_load(content)
            else:
                raise ValueError(f"Unsupported format: {format_type}")
            
            # Validate that it's a dictionary
            if not isinstance(datacontract, dict):
                raise ValueError("Invalid DataContract format")
            
            # Update session state
            st.session_state.datacontract = datacontract
            
            # Update completed sections based on imported data
            completed_sections = []
            for section in datacontract.keys():
                if datacontract[section]:  # Section has data
                    completed_sections.append(section)
            
            st.session_state.completed_sections = completed_sections
            
            return True
            
        except Exception as e:
            st.error(f"Failed to import DataContract: {str(e)}")
            return False

    def get_state_info(self) -> Dict[str, Any]:
        """
        Get information about the current state.
        
        Returns:
            Dictionary with state information
        """
        return {
            "state_file_exists": self.state_file.exists(),
            "state_file_path": str(self.state_file),
            "auto_save_enabled": self.auto_save_enabled,
            "last_modified": (
                datetime.fromtimestamp(self.state_file.stat().st_mtime).isoformat()
                if self.state_file.exists()
                else None
            ),
            "current_sections": len(getattr(st.session_state, "completed_sections", [])),
            "has_datacontract": bool(getattr(st.session_state, "datacontract", {}))
        }

    def backup_state(self, backup_name: Optional[str] = None) -> bool:
        """
        Create a backup of the current state.
        
        Args:
            backup_name: Optional name for the backup
            
        Returns:
            True if backup was successful, False otherwise
        """
        try:
            if backup_name is None:
                backup_name = f"backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            
            backup_file = self.config.data_dir / f"state_backup_{backup_name}.json"
            
            # Save current state to backup file
            state_data = {
                "timestamp": datetime.now().isoformat(),
                "backup_name": backup_name,
                "experience_level": getattr(st.session_state, "experience_level", None),
                "current_section": getattr(st.session_state, "current_section", None),
                "datacontract": getattr(st.session_state, "datacontract", {}),
                "completed_sections": getattr(st.session_state, "completed_sections", []),
                "show_welcome": getattr(st.session_state, "show_welcome", True),
                "navigation_history": getattr(st.session_state, "navigation_history", [])
            }
            
            with open(backup_file, "w", encoding="utf-8") as f:
                json.dump(state_data, f, indent=2, default=str)
            
            return True
            
        except Exception as e:
            st.error(f"Failed to create backup: {str(e)}")
            return False

    def list_backups(self) -> list:
        """
        List available state backups.
        
        Returns:
            List of backup file information
        """
        try:
            backup_files = list(self.config.data_dir.glob("state_backup_*.json"))
            backups = []
            
            for backup_file in backup_files:
                try:
                    with open(backup_file, "r", encoding="utf-8") as f:
                        backup_data = json.load(f)
                    
                    backups.append({
                        "file": backup_file.name,
                        "path": str(backup_file),
                        "name": backup_data.get("backup_name", "Unknown"),
                        "timestamp": backup_data.get("timestamp", "Unknown"),
                        "sections": len(backup_data.get("completed_sections", [])),
                        "has_datacontract": bool(backup_data.get("datacontract", {}))
                    })
                except (json.JSONDecodeError, KeyError, IOError):
                    # Skip corrupted backup files
                    continue
            
            # Sort by timestamp (newest first)
            backups.sort(key=lambda x: x["timestamp"], reverse=True)
            return backups
            
        except Exception as e:
            st.error(f"Failed to list backups: {str(e)}")
            return []

    def restore_backup(self, backup_file: str) -> bool:
        """
        Restore state from a backup file.
        
        Args:
            backup_file: Path to backup file
            
        Returns:
            True if restore was successful, False otherwise
        """
        try:
            backup_path = Path(backup_file)
            if not backup_path.exists():
                backup_path = self.config.data_dir / backup_file
            
            if not backup_path.exists():
                raise FileNotFoundError(f"Backup file not found: {backup_file}")
            
            with open(backup_path, "r", encoding="utf-8") as f:
                backup_data = json.load(f)
            
            # Restore state from backup
            if "experience_level" in backup_data:
                st.session_state.experience_level = backup_data["experience_level"]
            
            if "current_section" in backup_data:
                st.session_state.current_section = backup_data["current_section"]
            
            if "datacontract" in backup_data:
                st.session_state.datacontract = backup_data["datacontract"]
            
            if "completed_sections" in backup_data:
                st.session_state.completed_sections = backup_data["completed_sections"]
            
            if "show_welcome" in backup_data:
                st.session_state.show_welcome = backup_data["show_welcome"]
            
            if "navigation_history" in backup_data:
                st.session_state.navigation_history = backup_data["navigation_history"]
            
            # Save restored state as current state
            self.save_state()
            
            return True
            
        except Exception as e:
            st.error(f"Failed to restore backup: {str(e)}")
            return False