"""
VSCode-style welcome screen for ODCS IDE.

Professional landing page with storage configuration and session management.
"""

import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

import streamlit as st
import yaml

logger = logging.getLogger(__name__)


def render_welcome_ide() -> Optional[Dict[str, Any]]:
    """
    Render VSCode-style welcome screen.

    :returns: Action dictionary with type and data, or None
    """
    # Check if storage path is configured
    storage_path = st.session_state.get("storage_path")

    if not storage_path:
        return _render_storage_configuration()

    return _render_session_manager(storage_path)


def _render_storage_configuration() -> Optional[Dict[str, Any]]:
    """Render storage path configuration screen."""
    # Santander-themed welcome screen with animations
    st.markdown("""
    <style>
        @keyframes fadeIn {
            from {
                opacity: 0;
                transform: translateY(20px);
            }
            to {
                opacity: 1;
                transform: translateY(0);
            }
        }
        
        @keyframes slideIn {
            from {
                opacity: 0;
                transform: translateX(-20px);
            }
            to {
                opacity: 1;
                transform: translateX(0);
            }
        }
        
        .main-title {
            color: #EC0000;
            font-size: 3rem;
            font-weight: 700;
            margin-bottom: 0.5rem;
            text-align: center;
            animation: fadeIn 0.6s ease-out;
        }
        .tagline {
            color: #666666;
            font-size: 1.1rem;
            text-align: center;
            margin-bottom: 2rem;
            animation: fadeIn 0.8s ease-out;
        }
        .section-title {
            color: #EC0000;
            font-size: 1.2rem;
            font-weight: 600;
            margin-bottom: 1rem;
            animation: slideIn 0.6s ease-out;
        }
        .stButton>button[kind="primary"] {
            background-color: #EC0000 !important;
            border-color: #EC0000 !important;
        }
        .stButton>button[kind="primary"]:hover {
            background-color: #C00000 !important;
            border-color: #C00000 !important;
        }
        
        /* Custom container with visible background */
        div[data-testid="column"] > div[data-testid="stVerticalBlock"] > div[data-testid="stVerticalBlock"] {
            background-color: #f8f9fa;
            border: 1px solid #dee2e6;
            border-radius: 0.75rem;
            padding: 3rem 2.5rem;
            box-shadow: 0 4px 12px rgba(0,0,0,0.08);
            margin-top: 2rem;
            animation: fadeIn 0.5s ease-out;
        }
        
        /* Remove default Streamlit padding */
        .block-container {
            padding-top: 2rem;
            padding-bottom: 2rem;
        }
    </style>
    """, unsafe_allow_html=True)
    
    # Center horizontally with proper spacing
    col_left, col_center, col_right = st.columns([1, 2.5, 1])

    with col_center:
        # Use Streamlit container - this will get the background
        with st.container():
            # Logo and title
            st.markdown("""
            <div style='text-align: center; margin-bottom: 2.5rem;'>
                <h1 class='main-title'>ODCS IDE</h1>
                <p class='tagline'>An agentic IDE that helps you create ODCS DataContracts.</p>
            </div>
            """, unsafe_allow_html=True)

            # Get started section
            st.markdown("<h2 class='section-title'>Get started</h2>", unsafe_allow_html=True)

            # Initialize temp storage path if not set
            if "temp_storage_path" not in st.session_state:
                st.session_state.temp_storage_path = str(Path.home() / "odcs-workspace")

            storage_input = st.session_state.temp_storage_path

            # Two buttons: Open workspace and New session
            col1, col2 = st.columns(2)
            
            with col1:
                # Main action button - Open workspace
                if st.button("📁 Open workspace", use_container_width=True, type="primary"):
                    # Show loading spinner
                    with st.spinner("Opening folder picker..."):
                        # Open folder picker dialog
                        try:
                            import tkinter as tk
                            from tkinter import filedialog

                            # Create root window and hide it
                            root = tk.Tk()
                            root.withdraw()
                            root.wm_attributes('-topmost', 1)

                            # Open folder picker
                            start_dir = storage_input if storage_input and Path(
                                storage_input
                            ).exists() else str(Path.home())
                            selected_path = filedialog.askdirectory(
                                title="Select Workspace Folder",
                                initialdir=start_dir
                            )

                            # Clean up
                            root.destroy()

                            # Update and configure if user selected a path
                            if selected_path:
                                st.session_state.temp_storage_path = selected_path
                                path = Path(selected_path)
                                if _setup_storage_path(path):
                                    st.session_state.storage_path = str(path)
                                    st.session_state.storage_configured = True
                                    st.rerun()

                        except ImportError:
                            logger.error("tkinter not available")
                            st.error("Folder picker requires tkinter. Please install it.")
                        except Exception as e:
                            logger.error("Failed to open folder picker: %s", e)
                            st.error(f"Could not open folder picker: {str(e)}")

            with col2:
                # New session button
                if st.button("➕ New session", use_container_width=True):
                    st.session_state.show_new_session_form = True

            # Show new session form if requested
            if st.session_state.get("show_new_session_form"):
                st.markdown("<br>", unsafe_allow_html=True)
                with st.form("new_session_form"):
                    st.markdown("**Create New ODCS Session**")
                    session_name = st.text_input(
                        "Session name",
                        placeholder="e.g., customer-data-contract",
                        help="Enter a name for your new ODCS session"
                    )
                    
                    col1, col2 = st.columns(2)
                    with col1:
                        submitted = st.form_submit_button(
                            "Create",
                            type="primary",
                            use_container_width=True
                        )
                    with col2:
                        cancelled = st.form_submit_button(
                            "Cancel",
                            use_container_width=True
                        )
                    
                    if submitted and session_name:
                        # Create new session with loading feedback
                        with st.spinner("Creating session..."):
                            session_id = _create_new_session(session_name, storage_input)
                            if session_id:
                                st.session_state.show_new_session_form = False
                                
                                # Configure storage if not already done
                                if not st.session_state.get("storage_configured"):
                                    path = Path(storage_input)
                                    if _setup_storage_path(path):
                                        st.session_state.storage_path = storage_input
                                        st.session_state.storage_configured = True
                                
                                # Load the newly created session directly
                                sessions_dir = Path(storage_input) / "sessions"
                                session_file = sessions_dir / f"{session_id}.json"
                                
                                try:
                                    with open(session_file, encoding="utf-8") as f:
                                        session_data = json.load(f)
                                    
                                    # Set as current session to open IDE directly
                                    st.session_state.current_session = session_data
                                    st.success(f"✅ Session '{session_name}' created and opened!")
                                    st.rerun()
                                    
                                except Exception as e:
                                    logger.error("Failed to load new session: %s", e)
                                    st.error(f"Session created but failed to open: {e}")
                            else:
                                st.error("Failed to create session. Please try again.")
                    elif submitted:
                        st.error("Please enter a session name.")
                    elif cancelled:
                        st.session_state.show_new_session_form = False
                        st.rerun()

            # Show current path if set
            if storage_input:
                path = Path(storage_input)
                if path.exists() and path.is_dir():
                    st.markdown(
                        f"<p style='text-align: center; color: #666666; "
                        f"font-size: 0.85rem; margin-top: 1rem; "
                        f"animation: fadeIn 1s ease-out;'>"
                        f"📂 Current workspace: <code style='background: #e9ecef; "
                        f"padding: 0.2rem 0.5rem; border-radius: 0.25rem;'>"
                        f"{storage_input}</code></p>",
                        unsafe_allow_html=True
                    )
                else:
                    st.markdown(
                        f"<p style='text-align: center; color: #666666; "
                        f"font-size: 0.85rem; margin-top: 1rem; "
                        f"animation: fadeIn 1s ease-out;'>"
                        f"📂 Will create workspace: <code style='background: #e9ecef; "
                        f"padding: 0.2rem 0.5rem; border-radius: 0.25rem;'>"
                        f"{storage_input}</code></p>",
                        unsafe_allow_html=True
                    )

            # Recent sessions section
            st.markdown("<br>", unsafe_allow_html=True)
            st.markdown(
                "<hr style='border: 0; border-top: 1px solid #dee2e6; "
                "margin: 2rem 0 1.5rem 0;'>",
                unsafe_allow_html=True
            )
            st.markdown("<h2 class='section-title'>Recent sessions</h2>", unsafe_allow_html=True)

            # Get actual sessions if they exist
            recent_sessions = _get_recent_sessions_preview()
            
            # If no real sessions, show template examples
            if not recent_sessions:
                recent_sessions = _get_template_sessions()

            # Display sessions in two-column layout with staggered animation
            for idx, session in enumerate(recent_sessions[:5]):
                col1, col2, col3 = st.columns([2, 1, 1])
                with col1:
                    session_name = session.get('name', 'Untitled')
                    st.markdown(
                        f"<div style='padding: 0.5rem 0; font-weight: 500; "
                        f"font-size: 1rem;'>{session_name}</div>",
                        unsafe_allow_html=True
                    )
                    # Add last modified info
                    last_modified = session.get('last_modified', '')
                    if last_modified:
                        try:
                            from datetime import datetime
                            dt = datetime.fromisoformat(last_modified)
                            time_str = dt.strftime("%Y-%m-%d %H:%M")
                            st.caption(f"📅 Last modified: {time_str}")
                        except:
                            pass
                with col2:
                    # Show progress percentage with progress bar
                    progress = session.get('completion_percentage', 0)
                    st.caption("Progress")
                    st.progress(progress / 100)
                    st.caption(f"**{progress}%**")
                with col3:
                    st.markdown("<br>", unsafe_allow_html=True)  # Spacing
                    if st.button(
                        "Open",
                        key=f"open_{session.get('id', 'unknown')}",
                        use_container_width=True,
                        type="primary"
                    ):
                        with st.spinner(f"Loading session '{session_name}'..."):
                            st.session_state.open_session = session
                            st.rerun()
                
                # Divider between sessions
                if idx < len(recent_sessions[:5]) - 1:
                    st.markdown(
                        "<hr style='margin: 0.5rem 0; border: 0; border-top: 1px solid #e0e0e0;'>",
                        unsafe_allow_html=True
                    )

    return None


def _create_new_session(session_name: str, workspace_path: str) -> Optional[str]:
    """
    Create a new ODCS session with initial content.

    :param session_name: Name for the new session
    :param workspace_path: Workspace directory path
    :returns: Session ID if successful, None otherwise
    """
    try:
        workspace = Path(workspace_path)
        if not workspace.exists():
            if not _setup_storage_path(workspace):
                return None
        
        sessions_dir = workspace / "sessions"
        sessions_dir.mkdir(exist_ok=True)
        
        # Create session metadata
        session_id = f"{datetime.now().strftime('%Y%m%d_%H%M%S')}_{session_name}"
        session_file = sessions_dir / f"{session_id}.json"
        
        # Create initial ODCS contract content
        initial_content = {
            "dataContractSpecification": "1.0.0",
            "id": session_name.lower().replace(" ", "-"),
            "info": {
                "title": session_name,
                "version": "1.0.0",
                "description": "ODCS DataContract",
                "owner": "Data Team",
                "contact": {
                    "name": "Data Team",
                    "email": "data-team@company.com"
                }
            },
            "servers": {},
            "terms": {},
            "models": {}
        }
        
        # Convert to YAML
        content_yaml = yaml.dump(initial_content, default_flow_style=False, sort_keys=False)
        
        # Save content file
        content_file = sessions_dir / f"{session_id}.yaml"
        with open(content_file, "w", encoding="utf-8") as f:
            f.write(content_yaml)
        
        # Create session metadata
        metadata = {
            "id": session_id,
            "name": session_name,
            "template": "custom",
            "created": datetime.now().isoformat(),
            "last_modified": datetime.now().isoformat(),
            "last_saved": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "content": content_yaml,
            "format": "yaml",
            "completion_percentage": 15,  # Basic structure created
            "chat_history": [],
            "has_unsaved_changes": False,
            "file_path": str(session_file)
        }
        
        with open(session_file, "w", encoding="utf-8") as f:
            json.dump(metadata, f, indent=2)
        
        logger.info("Created new session: %s", session_name)
        return session_id
        
    except Exception as e:
        logger.error("Failed to create session: %s", e)
        return None


def _get_template_sessions() -> List[Dict[str, Any]]:
    """
    Get template sessions to display when no real sessions exist.

    :returns: List of template session metadata
    """
    return [
        {
            "id": "template_customer_data",
            "name": "customer-data-contract",
            "path": "C:\\Users\\jsdecastro\\odcs-workspace\\sessions",
            "last_modified": "2026-01-26T10:30:00",
            "completion_percentage": 75,
            "is_template": True
        },
        {
            "id": "template_transactions",
            "name": "transaction-streaming-contract",
            "path": "C:\\Users\\jsdecastro\\odcs-workspace\\sessions",
            "last_modified": "2026-01-25T15:45:00",
            "completion_percentage": 60,
            "is_template": True
        },
        {
            "id": "template_analytics",
            "name": "analytics-batch-contract",
            "path": "C:\\Users\\jsdecastro\\odcs-workspace\\sessions",
            "last_modified": "2026-01-24T09:20:00",
            "completion_percentage": 45,
            "is_template": True
        },
        {
            "id": "template_risk",
            "name": "risk-assessment-contract",
            "path": "C:\\Users\\jsdecastro\\odcs-workspace\\sessions",
            "last_modified": "2026-01-23T14:10:00",
            "completion_percentage": 30,
            "is_template": True
        },
        {
            "id": "template_compliance",
            "name": "compliance-reporting-contract",
            "path": "C:\\Users\\jsdecastro\\odcs-workspace\\sessions",
            "last_modified": "2026-01-22T11:00:00",
            "completion_percentage": 15,
            "is_template": True
        }
    ]


def _get_recent_sessions_preview() -> List[Dict[str, Any]]:
    """
    Get preview of recent sessions if storage is configured.

    :returns: List of recent session metadata
    """
    storage_path = st.session_state.get("temp_storage_path")
    if not storage_path:
        return []

    path = Path(storage_path)
    if not path.exists():
        return []

    sessions_dir = path / "sessions"
    if not sessions_dir.exists():
        return []

    sessions = []
    try:
        for session_file in sessions_dir.glob("*.json"):
            try:
                with open(session_file, encoding="utf-8") as f:
                    metadata = json.load(f)
                    metadata["file_path"] = str(session_file)
                    sessions.append(metadata)
            except Exception as e:
                logger.warning("Failed to load session %s: %s", session_file, e)

        # Sort by last modified
        sessions.sort(key=lambda x: x.get("last_modified", ""), reverse=True)

    except Exception as e:
        logger.error("Failed to load sessions: %s", e)

    return sessions

    
    return None


def _setup_storage_path(path: Path) -> bool:
    """
    Setup storage path with required directory structure.
    
    :param path: Storage path to setup
    :returns: True if successful
    """
    try:
        # Create main directory
        path.mkdir(parents=True, exist_ok=True)
        
        # Create subdirectories
        (path / "sessions").mkdir(exist_ok=True)
        (path / "templates").mkdir(exist_ok=True)
        (path / "exports").mkdir(exist_ok=True)
        
        # Create config file
        config = {
            "version": "1.0.0",
            "created": datetime.now().isoformat(),
            "workspace_path": str(path)
        }
        
        config_file = path / ".odcs-workspace.json"
        with open(config_file, "w", encoding="utf-8") as f:
            json.dump(config, f, indent=2)

        logger.info("Storage path configured: %s", path)
        return True

    except Exception as e:
        st.error(f"Failed to setup storage path: {e}")
        logger.error("Storage setup failed: %s", e)
        return False


def _render_session_manager(storage_path: str) -> Optional[Dict[str, Any]]:
    """
    Render session manager with recent sessions.
    
    :param storage_path: Configured storage path
    :returns: Action dictionary or None
    """
    path = Path(storage_path)
    
    # Header with Santander branding
    col1, col2 = st.columns([3, 1])

    with col1:
        st.markdown("""
        <div style='padding: 1rem 0;'>
            <h1 style='color: #EC0000; margin: 0;'>ODCS IDE</h1>
            <p style='color: #64748b; margin: 0.5rem 0 0 0;'>
                AI-Powered DataContract Development
            </p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("Settings", use_container_width=True):
            st.session_state.show_settings = True
    
    # Show settings dialog if requested
    if st.session_state.get("show_settings"):
        _render_settings_dialog(storage_path)
        return None
    
    st.markdown("---")
    
    # Action buttons
    col1, col2, col3 = st.columns(3)

    with col1:
        if st.button("New Session", type="primary", use_container_width=True):
            return {"action": "new_session"}

    with col2:
        if st.button("Import Contract", use_container_width=True):
            return {"action": "import_contract"}

    with col3:
        if st.button("Browse Templates", use_container_width=True):
            return {"action": "browse_templates"}
    
    st.markdown("---")
    
    # Recent sessions
    st.markdown("### Recent Sessions")
    
    sessions = _load_recent_sessions(path)
    
    if not sessions:
        st.info("No sessions yet. Create your first ODCS contract!")
    else:
        for session in sessions[:10]:  # Show last 10
            _render_session_card(session)
    
    return None


def _load_recent_sessions(path: Path) -> List[Dict[str, Any]]:
    """
    Load recent sessions from storage path.
    
    :param path: Storage path
    :returns: List of session metadata
    """
    sessions_dir = path / "sessions"
    sessions = []
    
    try:
        for session_file in sessions_dir.glob("*.json"):
            try:
                with open(session_file, encoding="utf-8") as f:
                    metadata = json.load(f)
                    metadata["file_path"] = str(session_file)
                    sessions.append(metadata)
            except Exception as e:
                logger.warning("Failed to load session %s: %s", session_file, e)

        # Sort by last modified
        sessions.sort(key=lambda x: x.get("last_modified", ""), reverse=True)

    except Exception as e:
        logger.error("Failed to load sessions: %s", e)
    
    return sessions


def _render_session_card(session: Dict[str, Any]) -> None:
    """
    Render a session card.
    
    :param session: Session metadata
    """
    with st.container():
        col1, col2, col3 = st.columns([3, 1, 1])
        
        with col1:
            st.markdown(f"**{session.get('name', 'Untitled')}**")
            st.caption(f"Modified: {session.get('last_modified', 'Unknown')}")
        
        with col2:
            completion = session.get('completion_percentage', 0)
            st.metric("Progress", f"{completion}%")
        
        with col3:
            if st.button("Open", key=f"open_{session.get('id')}", use_container_width=True):
                st.session_state.open_session = session
                st.rerun()
        
        st.markdown("---")


def _render_settings_dialog(storage_path: str) -> None:
    """
    Render settings dialog.
    
    :param storage_path: Current storage path
    """
    st.markdown("### Settings")
    
    # Storage path
    st.text_input("Storage Path", value=storage_path, disabled=True)
    
    if st.button("Change Storage Path"):
        st.session_state.storage_path = None
        st.session_state.storage_configured = False
        st.session_state.show_settings = False
        st.rerun()
    
    # Auto-save settings
    auto_save = st.checkbox(
        "Auto-save every 30 seconds",
        value=st.session_state.get("auto_save_enabled", True)
    )
    st.session_state.auto_save_enabled = auto_save
    
    # Validation settings
    live_validation = st.checkbox(
        "Live validation",
        value=st.session_state.get("live_validation", True)
    )
    st.session_state.live_validation = live_validation
    
    # Theme
    theme = st.selectbox(
        "Editor Theme",
        options=["Light", "Dark", "Auto"],
        index=0
    )
    st.session_state.editor_theme = theme
    
    if st.button("Close", type="primary"):
        st.session_state.show_settings = False
        st.rerun()
