"""
Session selector component for ODCS IDE.

Displays list of available sessions with progress tracking.
"""

import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

import streamlit as st

logger = logging.getLogger(__name__)


def render_session_selector() -> Optional[Dict[str, Any]]:
    """
    Render session selector screen.

    Shows list of available sessions with progress, last modified, and actions.

    :returns: Action dictionary with type and data, or None
    """
    # Header with Santander branding
    st.markdown("""
    <style>
        .session-header {
            color: #EC0000;
            font-size: 2rem;
            font-weight: 700;
            margin-bottom: 1rem;
        }
        .session-card {
            background-color: #f8f9fa;
            border: 1px solid #dee2e6;
            border-radius: 0.5rem;
            padding: 1.5rem;
            margin-bottom: 1rem;
            transition: box-shadow 0.2s;
        }
        .session-card:hover {
            box-shadow: 0 4px 12px rgba(236, 0, 0, 0.1);
        }
    </style>
    """, unsafe_allow_html=True)

    # Header
    col1, col2 = st.columns([3, 1])

    with col1:
        st.markdown("<h1 class='session-header'>Your ODCS Sessions</h1>", unsafe_allow_html=True)

    with col2:
        if st.button("➕ New Session", type="primary", use_container_width=True):
            return {"action": "new_session"}

    # Search bar
    search = st.text_input(
        "🔍 Search sessions",
        placeholder="Filter by name...",
        label_visibility="collapsed"
    )

    st.markdown("---")

    # Load sessions
    storage_path = st.session_state.get("storage_path")
    if not storage_path:
        st.error("No workspace configured")
        return None

    sessions = _load_all_sessions(Path(storage_path))

    # Filter by search
    if search:
        sessions = [
            s for s in sessions
            if search.lower() in s.get('name', '').lower()
        ]

    # Display sessions
    if not sessions:
        st.info("No sessions found. Create your first ODCS contract!")
        return None

    for session in sessions:
        with st.container():
            st.markdown("<div class='session-card'>", unsafe_allow_html=True)

            col1, col2, col3 = st.columns([3, 1, 1])

            with col1:
                st.markdown(f"### {session.get('name', 'Untitled')}")
                last_mod = session.get('last_modified', 'Unknown')
                if last_mod != 'Unknown':
                    try:
                        dt = datetime.fromisoformat(last_mod)
                        last_mod = dt.strftime("%Y-%m-%d %H:%M")
                    except Exception:
                        pass
                st.caption(f"📅 Last modified: {last_mod}")
                st.caption(f"📁 Template: {session.get('template', 'custom')}")

            with col2:
                # Progress
                progress = session.get('completion_percentage', 0)
                st.metric("Progress", f"{progress}%")
                st.progress(progress / 100)

            with col3:
                st.markdown("<br>", unsafe_allow_html=True)
                if st.button(
                    "Open",
                    key=f"open_{session.get('id', 'unknown')}",
                    use_container_width=True,
                    type="primary"
                ):
                    return {
                        "action": "open_session",
                        "session": session
                    }

            st.markdown("</div>", unsafe_allow_html=True)

    return None


def _load_all_sessions(workspace_path: Path) -> List[Dict[str, Any]]:
    """
    Load all sessions from workspace.

    :param workspace_path: Path to workspace directory
    :returns: List of session metadata dictionaries
    """
    sessions = []
    sessions_dir = workspace_path / "sessions"

    if not sessions_dir.exists():
        return sessions

    try:
        for session_file in sessions_dir.glob("*.json"):
            try:
                with open(session_file, encoding="utf-8") as f:
                    metadata = json.load(f)
                    metadata["file_path"] = str(session_file)
                    sessions.append(metadata)
            except Exception as e:
                logger.warning("Failed to load session %s: %s", session_file, e)

        # Sort by last modified (newest first)
        sessions.sort(
            key=lambda x: x.get("last_modified", ""),
            reverse=True
        )

    except Exception as e:
        logger.error("Failed to load sessions: %s", e)

    return sessions
