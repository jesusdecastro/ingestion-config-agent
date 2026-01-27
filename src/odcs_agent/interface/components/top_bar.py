"""Top bar component with session management controls."""

import streamlit as st
from pathlib import Path
import logging

from ..session_manager import SessionManager

logger = logging.getLogger(__name__)


def render_top_bar(session_manager: SessionManager) -> None:
    """Render professional top bar with session controls."""
    col1, col2, col3, col4, col5, col6 = st.columns([3, 3, 1, 1, 1, 1])

    with col1:
        st.markdown("**ODCS Agent**")

    with col2:
        session_name = st.session_state.get("session_name", "Untitled Session")
        st.caption(f"Session: {session_name}")

    with col3:
        if st.button("💾", help="Save session", use_container_width=True):
            _save_session(session_manager)

    with col4:
        if st.button("📁", help="Load session", use_container_width=True):
            _show_load_dialog(session_manager)

    with col5:
        if st.button("🆕", help="New session", use_container_width=True):
            _create_new_session(session_manager)

    with col6:
        if st.button("⚙️", help="Settings", use_container_width=True):
            _show_settings_dialog(session_manager)

    st.divider()


def _save_session(session_manager: SessionManager) -> None:
    """Save current session."""
    try:
        session_data = {
            "name": st.session_state.get("session_name", "Untitled"),
            "experience_level": st.session_state.get("experience_level"),
            "datacontract": st.session_state.get("datacontract", {}),
            "completed_sections": st.session_state.get("completed_sections", []),
            "current_section": st.session_state.get("current_section"),
            "chat_history": st.session_state.get("chat_history", []),
            "ui_state": {
                "show_welcome": st.session_state.get("show_welcome", False),
                "active_tab": st.session_state.get("active_tab", "form")
            }
        }

        session_manager.save_session(session_data)
        st.success("Session saved successfully")
        logger.info("Session saved")

    except Exception as e:
        st.error(f"Failed to save session: {e}")
        logger.error("Failed to save session: %s", e)


def _show_load_dialog(session_manager: SessionManager) -> None:
    """Show load session dialog."""
    st.session_state.show_load_dialog = True


def _create_new_session(session_manager: SessionManager) -> None:
    """Create new session with confirmation."""
    if st.session_state.get("confirm_new_session"):
        session_id = session_manager.create_new_session()
        st.session_state.clear()
        st.session_state.session_id = session_id
        st.session_state.session_name = "New Session"
        st.session_state.show_welcome = True
        st.success("New session created")
        st.rerun()
    else:
        st.session_state.confirm_new_session = True
        st.warning("Click again to confirm creating new session")


def _show_settings_dialog(session_manager: SessionManager) -> None:
    """Show settings dialog."""
    st.session_state.show_settings_dialog = True


def render_load_dialog(session_manager: SessionManager) -> None:
    """Render load session dialog."""
    st.markdown("### Load Session")

    sessions = session_manager.list_sessions()

    if not sessions:
        st.info("No saved sessions found")
        if st.button("Close"):
            st.session_state.show_load_dialog = False
            st.rerun()
        return

    for session in sessions[:10]:
        col1, col2, col3 = st.columns([3, 2, 1])

        with col1:
            st.markdown(f"**{session.name}**")

        with col2:
            progress_bar = "█" * int(session.progress_percentage / 10)
            st.caption(f"{progress_bar} {session.progress_percentage:.0f}%")

        with col3:
            if st.button("Load", key=f"load_{session.id}"):
                _load_session(session_manager, session.id)

        st.caption(f"Modified: {session.modified_at[:19]}")
        st.divider()

    st.markdown("### Import Session")
    uploaded_file = st.file_uploader(
        "Choose session file",
        type=["json"],
        key="session_import"
    )

    if uploaded_file:
        try:
            import tempfile
            with tempfile.NamedTemporaryFile(
                mode='wb',
                delete=False,
                suffix='.json'
            ) as tmp:
                tmp.write(uploaded_file.getvalue())
                tmp_path = Path(tmp.name)

            session_id = session_manager.import_session(tmp_path)
            tmp_path.unlink()

            st.success("Session imported successfully")
            _load_session(session_manager, session_id)

        except Exception as e:
            st.error(f"Failed to import session: {e}")
            logger.error("Failed to import session: %s", e)

    if st.button("Close"):
        st.session_state.show_load_dialog = False
        st.rerun()


def _load_session(session_manager: SessionManager, session_id: str) -> None:
    """Load session and update state."""
    try:
        session_data = session_manager.load_session(session_id)

        st.session_state.session_id = session_id
        st.session_state.session_name = session_data.get("name", "Untitled")
        st.session_state.experience_level = session_data.get("experience_level")
        st.session_state.datacontract = session_data.get("datacontract", {})
        st.session_state.completed_sections = session_data.get(
            "completed_sections", []
        )
        st.session_state.current_section = session_data.get("current_section")
        st.session_state.chat_history = session_data.get("chat_history", [])

        ui_state = session_data.get("ui_state", {})
        st.session_state.show_welcome = ui_state.get("show_welcome", False)
        st.session_state.active_tab = ui_state.get("active_tab", "form")

        st.session_state.show_load_dialog = False
        st.success(f"Loaded session: {session_data.get('name')}")
        st.rerun()

    except Exception as e:
        st.error(f"Failed to load session: {e}")
        logger.error("Failed to load session: %s", e)


def render_settings_dialog(session_manager: SessionManager) -> None:
    """Render settings dialog."""
    st.markdown("### Settings")

    current_storage = session_manager.storage_dir
    new_storage = st.text_input(
        "Storage Location",
        value=str(current_storage),
        help="Directory for storing sessions and data"
    )

    if st.button("Apply Storage Location"):
        try:
            new_path = Path(new_storage)
            session_manager.configure_storage_location(new_path)
            st.success(f"Storage location updated to: {new_storage}")
        except Exception as e:
            st.error(f"Failed to update storage location: {e}")

    st.divider()

    auto_save = st.checkbox(
        "Enable auto-save (every 30 seconds)",
        value=st.session_state.get("auto_save_enabled", True)
    )
    st.session_state.auto_save_enabled = auto_save

    st.divider()

    st.markdown("### Export Current Session")

    if st.button("Export Session"):
        try:
            session_id = st.session_state.get("session_id")
            if session_id:
                export_path = Path.home() / "Downloads" / f"session_{session_id}.json"
                session_manager.export_session(session_id, export_path)
                st.success(f"Session exported to: {export_path}")
            else:
                st.warning("No active session to export")
        except Exception as e:
            st.error(f"Failed to export session: {e}")

    if st.button("Close Settings"):
        st.session_state.show_settings_dialog = False
        st.rerun()
