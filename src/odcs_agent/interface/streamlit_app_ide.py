"""
Main ODCS IDE application with VSCode-style interface.

Professional IDE for creating and managing ODCS DataContracts with AI assistance.
"""

import json
import logging
import sys
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, Optional

import streamlit as st
import streamlit.components.v1 as components

from ..agent import AgentFactory
from ..config import get_config
from .components.professional_editor import render_professional_ide
from .components.session_selector import render_session_selector
from .components.template_selector import render_template_selector
from .components.welcome_ide import render_welcome_ide

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler('logs/odcs_ide.log', mode='a')
    ]
)
logger = logging.getLogger(__name__)


class ODCSIDEApp:
    """Main ODCS IDE application class."""

    def __init__(self):
        """Initialize the IDE application."""
        logger.info("=== ODCS IDE Initialization Started ===")

        try:
            self.config = get_config()
            logger.info("Configuration loaded")

            self._setup_page_config()
            logger.info("Page config set")

            self._initialize_session_state()
            logger.info("Session state initialized")

            self.agent = None
            self._agent_initialization_started = False

            logger.info("=== ODCS IDE Initialization Complete ===")

        except Exception as e:
            logger.error("Failed to initialize ODCS IDE: %s", e)
            raise

    def _setup_page_config(self) -> None:
        """Configure Streamlit page settings."""
        st.set_page_config(
            page_title="ODCS IDE",
            page_icon="💻",
            layout="wide",
            initial_sidebar_state="collapsed",
            menu_items={
                "Get Help": "https://github.com/example/odcs-ide",
                "Report a bug": "https://github.com/example/odcs-ide/issues",
                "About": "ODCS IDE - AI-Powered DataContract Development",
            },
        )

    def _initialize_session_state(self) -> None:
        """Initialize Streamlit session state variables."""
        defaults = {
            "initialized": True,
            "storage_path": None,
            "storage_configured": False,
            "current_session": None,
            "show_template_modal": False,
            "auto_save_enabled": True,
            "live_validation": True,
            "show_settings": False,
            "agent_initialized": False,
            "chat_history": [],
            "unsaved_changes": False,
            "manual_save": False,
            "trigger_validation": False,
            "open_session": None,
        }

        for key, value in defaults.items():
            if key not in st.session_state:
                st.session_state[key] = value

    def run(self) -> None:
        """Run the main IDE application with proper state machine."""
        logger.info("=== Starting ODCS IDE Run ===")

        try:
            self._apply_custom_css()

            # State machine based on boolean flags
            has_workspace = st.session_state.get("storage_configured", False)
            has_active_session = st.session_state.get("current_session") is not None
            show_template_modal = st.session_state.get("show_template_modal", False)

            # Debug logging
            logger.info(f"State check - workspace: {has_workspace}, session: {has_active_session}, modal: {show_template_modal}")
            if has_active_session:
                session_id = st.session_state.current_session.get("id", "unknown")
                logger.info(f"Active session ID: {session_id}")

            # State 1: No workspace configured
            if not has_workspace:
                self._render_welcome_view()

            # State 2: Template selector (creating new session)
            elif show_template_modal:
                self._render_template_selector_view()

            # State 3: Session selector (workspace set, no active session)
            elif not has_active_session:
                self._render_session_selector_view()

            # State 4: IDE view (active session)
            else:
                logger.info("Rendering editor view")
                self._render_editor_view()

            # Auto-save if enabled and session active
            if (st.session_state.get("auto_save_enabled") and
                st.session_state.get("current_session")):
                self._auto_save_session()

            logger.info("=== ODCS IDE Run Complete ===")

        except Exception as e:
            logger.error("Error during IDE run: %s", e)
            logger.exception("Full traceback:")
            st.error(f"Application error: {e}")

    def _apply_custom_css(self) -> None:
        """Apply custom CSS for professional IDE styling with Santander branding."""
        st.markdown(
            """
            <style>
            /* Santander Brand Colors */
            :root {
                --santander-red: #EC0000;
                --santander-dark-red: #C00000;
                --santander-white: #FFFFFF;
                --santander-gray: #F5F5F5;
            }

            /* Main container - compact */
            .main .block-container {
                padding-top: 0rem;
                padding-bottom: 0.5rem;
                padding-left: 1rem;
                padding-right: 1rem;
                max-width: 100%;
            }

            /* Remove Streamlit branding */
            #MainMenu {visibility: hidden;}
            footer {visibility: hidden;}
            header {visibility: hidden;}

            /* Enhanced code editor with Santander accent */
            .stTextArea textarea {
                font-family: 'Fira Code', 'Consolas', 'Monaco', 'Courier New', monospace !important;
                font-size: 13px !important;
                line-height: 1.5 !important;
                background-color: #1e1e1e !important;
                color: #d4d4d4 !important;
                border: 1px solid #3c3c3c !important;
                border-radius: 6px !important;
                padding: 12px !important;
                tab-size: 2;
            }

            .stTextArea textarea::placeholder {
                color: #6c757d !important;
                opacity: 0.8 !important;
            }

            .stTextArea textarea:focus {
                border-color: var(--santander-red) !important;
                box-shadow: 0 0 0 2px rgba(236, 0, 0, 0.15) !important;
                outline: none !important;
            }

            /* Scrollbar for editor */
            .stTextArea textarea::-webkit-scrollbar {
                width: 10px;
                height: 10px;
            }

            .stTextArea textarea::-webkit-scrollbar-track {
                background: #1e1e1e;
            }

            .stTextArea textarea::-webkit-scrollbar-thumb {
                background: #424242;
                border-radius: 5px;
            }

            .stTextArea textarea::-webkit-scrollbar-thumb:hover {
                background: var(--santander-red);
            }

            /* Button styling with Santander colors */
            .stButton > button {
                border-radius: 4px;
                font-weight: 500;
                font-size: 0.85rem;
                transition: all 0.2s ease;
                border: 1px solid #ddd;
                padding: 0.4rem 0.8rem;
                height: 2.5rem;
            }

            .stButton > button:hover {
                transform: translateY(-1px);
                box-shadow: 0 2px 6px rgba(0,0,0,0.12);
                border-color: var(--santander-red);
            }

            /* Primary button with Santander red */
            .stButton>button[kind="primary"] {
                background-color: var(--santander-red);
                border-color: var(--santander-red);
                color: white;
            }

            .stButton>button[kind="primary"]:hover {
                background-color: var(--santander-dark-red);
                border-color: var(--santander-dark-red);
            }

            /* Form styling - compact */
            .stForm {
                border: none;
                padding: 0;
            }

            /* Metrics - compact */
            [data-testid="stMetricValue"] {
                font-size: 1.2rem;
                font-weight: 600;
                color: var(--santander-red);
            }

            [data-testid="stMetricLabel"] {
                font-size: 0.75rem;
                color: #666;
                display: none;
            }

            /* Selectbox - compact */
            .stSelectbox {
                margin-bottom: 0;
            }

            .stSelectbox > div > div {
                font-size: 0.85rem;
                padding: 0.4rem 0.8rem;
            }

            /* Success/Error messages - compact */
            .stSuccess, .stError, .stWarning, .stInfo {
                border-radius: 4px;
                padding: 0.5rem 0.75rem;
                border-left: 3px solid;
                font-size: 0.85rem;
            }

            .stSuccess {
                border-left-color: #28a745;
                background-color: #d4edda;
            }

            .stError {
                border-left-color: var(--santander-red);
                background-color: #f8d7da;
            }

            .stWarning {
                border-left-color: #ffc107;
                background-color: #fff3cd;
            }

            .stInfo {
                border-left-color: #17a2b8;
                background-color: #d1ecf1;
            }

            /* Divider - minimal */
            hr {
                margin: 0.75rem 0;
                border: none;
                border-top: 1px solid #e0e0e0;
            }

            /* Caption - compact */
            .stCaption {
                color: #666;
                font-size: 0.75rem;
                margin-top: 0.25rem;
            }

            /* Chat container - compact */
            .stChatMessage {
                padding: 0.5rem;
                margin-bottom: 0.5rem;
            }

            /* Column gaps - minimal */
            [data-testid="column"] {
                padding: 0 0.25rem;
            }

            /* Expander - compact */
            .streamlit-expanderHeader {
                font-weight: 500;
                font-size: 0.9rem;
                border-radius: 4px;
                background-color: #f8f9fa;
                padding: 0.5rem 0.75rem;
            }

            /* Text input - compact */
            .stTextInput > div > div > input {
                font-size: 0.85rem;
                padding: 0.4rem 0.8rem;
                height: 2.5rem;
            }

            /* Markdown headings - compact */
            .main h1 {
                font-size: 1.8rem;
                margin-top: 0.5rem;
                margin-bottom: 0.5rem;
            }

            .main h2 {
                font-size: 1.4rem;
                margin-top: 0.5rem;
                margin-bottom: 0.5rem;
            }

            .main h3 {
                font-size: 1.1rem;
                margin-top: 0.5rem;
                margin-bottom: 0.5rem;
                color: var(--santander-red);
            }

            /* Remove extra spacing */
            .element-container {
                margin-bottom: 0.5rem;
            }

            /* Compact chat input */
            .stChatInput {
                margin-top: 0.5rem;
            }

            .stChatInput > div {
                padding: 0.5rem;
            }

            /* Chat message styling */
            .stChatMessage {
                background-color: #f8f9fa;
                border-radius: 6px;
                padding: 0.75rem;
                margin-bottom: 0.5rem;
                border-left: 3px solid #EC0000;
            }

            /* Chat input styling */
            .stChatInput {
                border-top: 2px solid #e0e0e0;
                padding-top: 0.75rem;
                margin-top: 0.5rem;
            }

            .stChatInput input {
                border: 2px solid #EC0000 !important;
                border-radius: 6px !important;
                font-size: 0.9rem !important;
                padding: 0.75rem !important;
            }

            .stChatInput input:focus {
                box-shadow: 0 0 0 2px rgba(236, 0, 0, 0.2) !important;
                outline: none !important;
            }

            /* Chat container scrolling */
            [data-testid="stVerticalBlock"] {
                overflow-y: auto;
                overflow-x: hidden;
            }

            /* Ensure chat messages stay within container */
            .stChatMessage > div {
                max-width: 100%;
                word-wrap: break-word;
            }

            /* Pending changes approval - highly visible */
            .stButton>button[key="accept_changes_top"] {
                background: linear-gradient(90deg, #28a745 0%, #20c997 100%) !important;
                border: none !important;
                color: white !important;
                font-weight: 600 !important;
                font-size: 1rem !important;
                padding: 0.75rem 1.5rem !important;
                box-shadow: 0 4px 12px rgba(40, 167, 69, 0.4) !important;
            }

            .stButton>button[key="accept_changes_top"]:hover {
                transform: translateY(-2px) !important;
                box-shadow: 0 6px 16px rgba(40, 167, 69, 0.5) !important;
            }

            .stButton>button[key="reject_changes_top"] {
                background: #6c757d !important;
                border: none !important;
                color: white !important;
                font-weight: 600 !important;
                font-size: 1rem !important;
                padding: 0.75rem 1.5rem !important;
            }
            </style>
            """,
            unsafe_allow_html=True,
        )

    def _render_welcome_view(self) -> None:
        """Render welcome screen (no workspace configured)."""
        render_welcome_ide()

        # After workspace configured, transition to session selector
        if st.session_state.get("storage_configured"):
            st.rerun()

        # Handle opening session from welcome (if created)
        if st.session_state.get("open_session"):
            session_metadata = st.session_state.open_session
            self._load_session(session_metadata)
            st.session_state.open_session = None
            st.rerun()

    def _render_session_selector_view(self) -> None:
        """Render session selector (workspace set, no active session)."""
        action = render_session_selector()

        if action:
            action_type = action.get("action")

            if action_type == "new_session":
                # Show template selector
                st.session_state.show_template_modal = True
                st.rerun()

            elif action_type == "open_session":
                # Load and open session
                session_metadata = action.get("session")
                self._load_session(session_metadata)
                st.rerun()

    def _render_template_selector_view(self) -> None:
        """Render template selector (creating new session)."""
        st.markdown("## Choose a Template")

        storage_path = st.session_state.get("storage_path", "")
        selected_template = render_template_selector(storage_path)

        if selected_template is not None:
            # Validate template before creating session
            if isinstance(selected_template, dict):
                # Create session from template and open IDE
                self._create_new_session_from_template(selected_template)
                st.session_state.show_template_modal = False
                st.rerun()
            else:
                logger.error("Invalid template type: %s", type(selected_template))
                st.error("Invalid template format. Please select a different template.")

        # Back button
        if st.button("← Back to Sessions"):
            st.session_state.show_template_modal = False
            st.rerun()

    def _render_editor_view(self) -> None:
        """Render main IDE view (active session)."""
        if not st.session_state.get("current_session"):
            st.error("No active session")
            if st.button("← Back to Sessions"):
                st.rerun()
            return

        # Get session data
        session_data = st.session_state.current_session

        # Add unsaved changes protection
        self._add_unsaved_changes_protection(session_data)

        # Initialize agent status if not present
        if "agent_status" not in st.session_state:
            st.session_state.agent_status = "not_started"

        # Get agent status
        agent_status = st.session_state.agent_status

        # Get or initialize agent (cached in session state)
        agent = self._get_or_initialize_agent_cached()

        try:
            # Render professional IDE
            action = render_professional_ide(session_data, agent, agent_status)

            # Handle close session action
            if action and isinstance(action, dict) and action.get("action") == "close_session":
                # Check for unsaved changes before closing
                if session_data.get("has_unsaved_changes"):
                    if not st.session_state.get("confirm_close"):
                        st.warning("You have unsaved changes. Save before closing?")
                        col1, col2, col3 = st.columns(3)
                        with col1:
                            if st.button("Save & Close", type="primary"):
                                self._save_session(session_data)
                                st.session_state.current_session = None
                                st.rerun()
                        with col2:
                            if st.button("Close Without Saving"):
                                st.session_state.current_session = None
                                st.rerun()
                        with col3:
                            if st.button("Cancel"):
                                pass
                        return
                st.session_state.current_session = None
                st.rerun()

            # Handle manual save
            if st.session_state.get("manual_save"):
                if self._save_session(session_data):
                    st.success("✅ Session saved")
                st.session_state.manual_save = False

        except Exception as e:
            logger.error("Error rendering editor: %s", e)
            st.error(f"Editor error: {e}")
            if st.button("← Back to Sessions"):
                st.session_state.current_session = None
                st.rerun()

    def _add_unsaved_changes_protection(self, session_data: Dict[str, Any]) -> None:
        """
        Add JavaScript to protect against data loss on page refresh.

        :param session_data: Current session data
        """
        has_unsaved_changes = session_data.get("has_unsaved_changes", False)

        # Inject JavaScript to handle beforeunload event
        js_code = f"""
        <script>
        (function() {{
            const hasUnsavedChanges = {'true' if has_unsaved_changes else 'false'};

            // Remove any existing listener first
            window.onbeforeunload = null;

            if (hasUnsavedChanges) {{
                // Add listener for page refresh/close
                window.onbeforeunload = function(e) {{
                    // Standard way to show confirmation dialog
                    const confirmationMessage = 'You have unsaved changes. Are you sure you want to leave?';

                    // For modern browsers
                    e.preventDefault();
                    e.returnValue = confirmationMessage;

                    // For older browsers
                    return confirmationMessage;
                }};

                console.log('Unsaved changes protection enabled');
            }} else {{
                console.log('No unsaved changes - protection disabled');
            }}
        }})();
        </script>
        """

        # Inject the JavaScript
        st.components.v1.html(js_code, height=0)

    def _get_or_initialize_agent_cached(self) -> Optional[Any]:
        """Get or initialize AI agent with proper caching."""
        # Return cached agent if available and ready
        if hasattr(st.session_state, 'agent') and st.session_state.agent:
            if st.session_state.agent_status != "ready":
                st.session_state.agent_status = "ready"
            return st.session_state.agent

        # Check if initialization failed
        if st.session_state.agent_status == "failed":
            return None

        # Initialize agent if not started
        if st.session_state.agent_status == "not_started":
            st.session_state.agent_status = "initializing"
            
            try:
                logger.info("Initializing AI agent...")
                agent = AgentFactory.create_agent_with_fallbacks(
                    config=self.config,
                    enable_rag=True,
                    enable_templates=True
                )
                st.session_state.agent = agent
                st.session_state.agent_status = "ready"
                logger.info("AI agent initialized successfully")
                # Force rerun to update UI
                st.rerun()
            except Exception as e:
                logger.error("Agent initialization failed: %s", e)
                st.session_state.agent_status = "failed"
                st.session_state.agent_error = str(e)
                return None
        
        # Still initializing
        return None

    def _initialize_agent(self) -> None:
        """Initialize the AI agent."""
        logger.info("Initializing AI agent...")

        try:
            self.agent = AgentFactory.create_agent_with_fallbacks(
                config=self.config,
                enable_rag=True,
                enable_templates=True
            )

            st.session_state.agent = self.agent
            st.session_state.agent_initialized = True
            logger.info("AI agent initialized successfully")

        except Exception as e:
            logger.error("Failed to initialize AI agent: %s", e)
            raise

    def _create_new_session_from_template(
        self,
        template: Dict[str, Any]
    ) -> None:
        """
        Create new session from template.

        :param template: Template data
        """
        import yaml

        # Validate template is not None
        if template is None:
            logger.error("Template is None, cannot create session")
            st.error("Invalid template selected. Please try again.")
            return

        session_id = datetime.now().strftime("%Y%m%d_%H%M%S")
        template_name = template.get("name", "custom")

        # Convert template dict to YAML string if needed
        content = template.get("content", "")
        if content is None:
            content = ""
        elif isinstance(content, dict):
            content = yaml.dump(content, default_flow_style=False, sort_keys=False)

        session_data = {
            "id": session_id,
            "name": template_name,
            "template": template_name,
            "created": datetime.now().isoformat(),
            "last_modified": datetime.now().isoformat(),
            "last_saved": "Never",
            "content": content,
            "format": "yaml",
            "completion_percentage": self._calculate_completion(content),
            "chat_history": [],
            "has_unsaved_changes": True
        }

        # Save session immediately
        st.session_state.current_session = session_data
        self._save_session(session_data)
        logger.info("Created new session: %s", session_id)

    def _save_session(self, session_data: Dict[str, Any]) -> bool:
        """
        Save session to storage.

        :param session_data: Session data to save
        :returns: True if successful
        """
        try:
            storage_path = Path(st.session_state.storage_path)
            sessions_dir = storage_path / "sessions"
            sessions_dir.mkdir(exist_ok=True)

            session_id = session_data["id"]
            session_file = sessions_dir / f"{session_id}.json"

            # Update metadata
            session_data["last_modified"] = datetime.now().isoformat()
            session_data["last_saved"] = datetime.now().strftime(
                "%Y-%m-%d %H:%M:%S"
            )
            session_data["has_unsaved_changes"] = False

            # Recalculate completion
            content = session_data.get("content", "")
            session_data["completion_percentage"] = (
                self._calculate_completion(content)
            )

            # Save session metadata
            with open(session_file, "w", encoding="utf-8") as f:
                json.dump(session_data, f, indent=2)

            # Save contract content separately
            content_file = sessions_dir / f"{session_id}.yaml"
            with open(content_file, "w", encoding="utf-8") as f:
                f.write(content)

            logger.info("Session saved: %s", session_id)
            return True

        except Exception as e:
            logger.error("Failed to save session: %s", e)
            st.error(f"Failed to save session: {e}")
            return False

    def _auto_save_session(self) -> None:
        """Auto-save current session if changes exist."""
        session_data = st.session_state.get("current_session")

        if session_data and session_data.get("has_unsaved_changes"):
            # Check if enough time has passed since last save
            last_save_time = session_data.get("last_auto_save", 0)
            current_time = datetime.now().timestamp()

            if current_time - last_save_time > 30:  # 30 seconds
                self._save_session(session_data)
                session_data["last_auto_save"] = current_time
                logger.debug("Auto-saved session")

    def _load_session(self, session_metadata: Dict[str, Any]) -> None:
        """
        Load session from storage.

        :param session_metadata: Session metadata
        """
        try:
            session_file = Path(session_metadata["file_path"])

            with open(session_file, encoding="utf-8") as f:
                session_data = json.load(f)

            # Load chat history if not present
            if "chat_history" not in session_data:
                session_data["chat_history"] = []

            # Set current session
            st.session_state.current_session = session_data
            
            # Ensure storage is configured (derive from session file path)
            if not st.session_state.get("storage_configured"):
                # Get storage path from session file path
                storage_path = session_file.parent.parent
                st.session_state.storage_path = str(storage_path)
                st.session_state.storage_configured = True
                logger.info("Storage configured from session: %s", storage_path)
            
            logger.info("Loaded session: %s", session_data['id'])

        except Exception as e:
            logger.error("Failed to load session: %s", e)
            st.error(f"Failed to load session: {e}")

    def _calculate_completion(self, content: str) -> int:
        """
        Calculate completion percentage of ODCS contract.

        :param content: YAML/JSON content
        :returns: Percentage 0-100
        """
        if not content or not content.strip():
            return 0

        try:
            import yaml

            data = yaml.safe_load(content)
            if not data or not isinstance(data, dict):
                return 0

            # Required fields (60% weight)
            required = [
                'dataContractSpecification',
                'id',
                'info',
                'servers',
                'terms',
                'models'
            ]

            filled_required = sum(
                1 for field in required
                if field in data and data[field]
            )
            required_score = (filled_required / len(required)) * 60

            # Optional fields (20% weight)
            optional = ['tags', 'links', 'examples', 'quality']
            filled_optional = sum(
                1 for field in optional
                if field in data and data[field]
            )
            optional_score = (filled_optional / len(optional)) * 20

            # Basic validation (20% weight)
            validation_score = 20 if filled_required >= len(required) * 0.8 else 0

            return int(required_score + optional_score + validation_score)

        except Exception as e:
            logger.warning("Failed to calculate completion: %s", e)
            return 0


def main():
    """Main entry point for the ODCS IDE application."""
    app = ODCSIDEApp()
    app.run()


if __name__ == "__main__":
    main()
