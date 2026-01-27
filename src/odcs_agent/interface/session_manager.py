"""Session management for ODCS Agent with save/load/import functionality."""

import json
import uuid
from pathlib import Path
from typing import Dict, Any, List, Optional
from datetime import datetime
from dataclasses import dataclass, asdict
import logging

logger = logging.getLogger(__name__)


@dataclass
class SessionMetadata:
    """Session metadata."""
    
    id: str
    name: str
    created_at: str
    modified_at: str
    experience_level: Optional[str] = None
    progress_percentage: float = 0.0


class SessionManager:
    """Manage ODCS Agent sessions with persistence."""
    
    def __init__(self, storage_dir: Optional[Path] = None):
        """Initialize session manager.
        
        :param storage_dir: Directory for session storage
        """
        self.storage_dir = storage_dir or self._get_default_storage_dir()
        self.sessions_dir = self.storage_dir / "sessions"
        self.sessions_dir.mkdir(parents=True, exist_ok=True)
        
        self.current_session_id: Optional[str] = None
        logger.info(f"SessionManager initialized with storage: {self.storage_dir}")
    
    @staticmethod
    def _get_default_storage_dir() -> Path:
        """Get default storage directory."""
        return Path.home() / ".odcs_agent"
    
    def create_new_session(
        self, 
        name: Optional[str] = None,
        experience_level: Optional[str] = None
    ) -> str:
        """Create a new session.
        
        :param name: Session name
        :param experience_level: User experience level
        :returns: Session ID
        """
        session_id = str(uuid.uuid4())
        timestamp = datetime.now().isoformat()
        
        session_data = {
            "id": session_id,
            "name": name or f"Session {datetime.now().strftime('%Y-%m-%d %H:%M')}",
            "created_at": timestamp,
            "modified_at": timestamp,
            "experience_level": experience_level,
            "datacontract": {},
            "completed_sections": [],
            "current_section": None,
            "validation_results": {},
            "chat_history": [],
            "ui_state": {
                "show_welcome": True,
                "active_tab": "form",
                "sidebar_collapsed": False
            }
        }
        
        self._save_session_data(session_id, session_data)
        self.current_session_id = session_id
        
        logger.info(f"Created new session: {session_id} - {session_data['name']}")
        return session_id
    
    def save_session(self, session_data: Dict[str, Any]) -> None:
        """Save current session.
        
        :param session_data: Complete session data
        """
        if not self.current_session_id:
            self.current_session_id = self.create_new_session()
        
        session_data["id"] = self.current_session_id
        session_data["modified_at"] = datetime.now().isoformat()
        
        self._save_session_data(self.current_session_id, session_data)
        logger.info(f"Saved session: {self.current_session_id}")
    
    def load_session(self, session_id: str) -> Dict[str, Any]:
        """Load an existing session.
        
        :param session_id: Session ID to load
        :returns: Session data
        """
        session_file = self.sessions_dir / f"{session_id}.json"
        
        if not session_file.exists():
            raise FileNotFoundError(f"Session not found: {session_id}")
        
        with open(session_file, 'r', encoding='utf-8') as f:
            session_data = json.load(f)
        
        self.current_session_id = session_id
        logger.info(f"Loaded session: {session_id}")
        
        return session_data
    
    def list_sessions(self) -> List[SessionMetadata]:
        """List all available sessions.
        
        :returns: List of session metadata
        """
        sessions = []
        
        for session_file in self.sessions_dir.glob("*.json"):
            try:
                with open(session_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                
                # Calculate progress
                completed = len(data.get("completed_sections", []))
                total = 5  # Total ODCS sections
                progress = (completed / total) * 100 if total > 0 else 0
                
                sessions.append(SessionMetadata(
                    id=data["id"],
                    name=data["name"],
                    created_at=data["created_at"],
                    modified_at=data.get("modified_at", data["created_at"]),
                    experience_level=data.get("experience_level"),
                    progress_percentage=progress
                ))
            except Exception as e:
                logger.warning(f"Failed to load session {session_file}: {e}")
                continue
        
        # Sort by modified date (most recent first)
        sessions.sort(key=lambda x: x.modified_at, reverse=True)
        
        return sessions
    
    def delete_session(self, session_id: str) -> None:
        """Delete a session.
        
        :param session_id: Session ID to delete
        """
        session_file = self.sessions_dir / f"{session_id}.json"
        
        if session_file.exists():
            session_file.unlink()
            logger.info(f"Deleted session: {session_id}")
        
        if self.current_session_id == session_id:
            self.current_session_id = None
    
    def export_session(
        self, 
        session_id: str, 
        export_path: Path
    ) -> None:
        """Export session to a file.
        
        :param session_id: Session ID to export
        :param export_path: Path to export file
        """
        session_data = self.load_session(session_id)
        
        with open(export_path, 'w', encoding='utf-8') as f:
            json.dump(session_data, f, indent=2)
        
        logger.info(f"Exported session {session_id} to {export_path}")
    
    def import_session(self, import_path: Path) -> str:
        """Import session from a file.
        
        :param import_path: Path to import file
        :returns: New session ID
        """
        with open(import_path, 'r', encoding='utf-8') as f:
            session_data = json.load(f)
        
        # Generate new session ID
        new_id = str(uuid.uuid4())
        session_data["id"] = new_id
        session_data["imported_at"] = datetime.now().isoformat()
        session_data["modified_at"] = datetime.now().isoformat()
        
        # Update name to indicate import
        original_name = session_data.get("name", "Imported Session")
        session_data["name"] = f"{original_name} (Imported)"
        
        self._save_session_data(new_id, session_data)
        self.current_session_id = new_id
        
        logger.info(f"Imported session as {new_id} from {import_path}")
        return new_id
    
    def _save_session_data(
        self, 
        session_id: str, 
        session_data: Dict[str, Any]
    ) -> None:
        """Save session data to file."""
        session_file = self.sessions_dir / f"{session_id}.json"
        
        with open(session_file, 'w', encoding='utf-8') as f:
            json.dump(session_data, f, indent=2)
    
    def get_session_file_path(self, session_id: str) -> Path:
        """Get path to session file."""
        return self.sessions_dir / f"{session_id}.json"
    
    def configure_storage_location(self, new_location: Path) -> None:
        """Change storage location.
        
        :param new_location: New storage directory
        """
        new_location.mkdir(parents=True, exist_ok=True)
        self.storage_dir = new_location
        self.sessions_dir = new_location / "sessions"
        self.sessions_dir.mkdir(parents=True, exist_ok=True)
        
        logger.info(f"Storage location changed to: {new_location}")
