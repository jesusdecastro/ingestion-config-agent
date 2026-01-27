"""
Main Streamlit application for ODCS Agent Guide.

This module implements the progressive Streamlit interface with experience levels,
navigation, and wizard framework for creating ODCS DataContracts.
"""

import streamlit as st
from typing import Dict, Any, Optional
import json
import logging
from pathlib import Path
import sys
import os
from datetime import datetime

from ..models.system_models import ExperienceLevel, ODCSSection
from ..config import get_config
from ..agent import create_minimal_agent, AgentFactory
from .components.welcome import render_welcome_screen
from .components.navigation import render_navigation
from .components.wizard import render_section_wizard
from .components.progress import render_progress_tracker
from .components.chat import render_chat_interface, render_chat_sidebar
from .components.ide import render_odcs_ide, render_simple_ide
from .state_manager import StateManager
from .session_manager import SessionManager

# Configure comprehensive logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler('logs/streamlit_app.log', mode='a')
    ]
)
logger = logging.getLogger(__name__)


class ODCSStreamlitApp:
    """Main Streamlit application class for ODCS Agent Guide."""

    def __init__(self):
        """Initialize the Streamlit application with progressive loading."""
        logger.info("=== ODCS Streamlit App Initialization Started ===")
        
        try:
            # 1. IMMEDIATE: Load config and setup page (fast)
            self.config = get_config()
            logger.info("Configuration loaded successfully")
            
            self._setup_page_config()
            logger.info("Page config set up")
            
            # 2. IMMEDIATE: Initialize session state (fast)
            self._initialize_session_state()
            logger.info("Session state initialized")
            
            # 3. IMMEDIATE: Initialize managers (fast)
            self.state_manager = StateManager()
            self.session_manager = SessionManager()
            logger.info("Managers initialized")
            
            # 4. DEFERRED: Agent initialization will happen on-demand
            self.agent = None
            self._agent_initialization_started = False
            self._agent_initialization_error = None
            
            logger.info("=== ODCS Streamlit App Initialization Complete (UI Ready) ===")
            
        except Exception as e:
            logger.error(f"Failed to initialize ODCS Streamlit App: {e}")
            logger.exception("Full traceback:")
            raise

    def _get_or_initialize_agent(self):
        """Get agent with lazy initialization and loading states."""
        # If agent is already initialized, return it
        if self.agent is not None:
            return self.agent
        
        # If agent is in session state, use it
        if hasattr(st.session_state, 'agent') and st.session_state.agent is not None:
            self.agent = st.session_state.agent
            return self.agent
        
        # If initialization hasn't started, start it
        if not self._agent_initialization_started:
            self._agent_initialization_started = True
            
            # Show loading state
            with st.spinner("Initializing AI Agent with AWS Bedrock..."):
                st.info("**First-time setup:** Connecting to AWS Bedrock Claude Sonnet 4.5...")
                
                try:
                    self._initialize_agent()
                    st.success("✅ **Agent Ready!** Claude Sonnet 4.5 connected successfully.")
                    return self.agent
                    
                except Exception as e:
                    self._agent_initialization_error = str(e)
                    st.error(f"❌ **Agent initialization failed:** {e}")
                    st.warning("🔧 **Troubleshooting:** Check AWS credentials and Bedrock access.")
                    return None
        
        # If initialization failed, show error
        if self._agent_initialization_error:
            st.error(f"❌ **Agent unavailable:** {self._agent_initialization_error}")
            if st.button("🔄 Retry Agent Initialization"):
                self._agent_initialization_started = False
                self._agent_initialization_error = None
                st.rerun()
            return None
        
        # Initialization in progress
        st.info("⏳ **Agent initializing...** Please wait a moment.")
        return None
    def _initialize_agent(self) -> None:
        """Initialize the ODCS Agent with AWS Bedrock - called on-demand."""
        logger.info("Starting on-demand agent initialization with AWS Bedrock...")
        
        # Verify AWS credentials first
        try:
            import boto3
            session = boto3.Session(profile_name=os.getenv('AWS_PROFILE', 'tribu-aws'))
            sts = session.client('sts')
            identity = sts.get_caller_identity()
            logger.info(f"AWS Identity confirmed: {identity.get('Arn', 'Unknown')}")
        except Exception as e:
            logger.error(f"AWS credentials verification failed: {e}")
            raise RuntimeError(f"AWS credentials not properly configured: {e}") from e
        
        try:
            # Create agent with Bedrock - no fallbacks
            logger.info("Creating ODCS Agent with AWS Bedrock...")
            self.agent = AgentFactory.create_agent_with_fallbacks(
                config=self.config,
                enable_rag=True,
                enable_templates=True
            )
            logger.info("ODCS Agent initialized successfully with AWS Bedrock")
            
            # Store agent in session state for persistence
            st.session_state.agent = self.agent
            st.session_state.agent_initialized = True
            logger.info("Agent stored in session state")
                
        except Exception as e:
            logger.error(f"Failed to initialize ODCS Agent with Bedrock: {e}")
            logger.exception("Full traceback for agent initialization failure:")
            raise RuntimeError(f"ODCS Agent initialization failed: {e}") from e

    def _setup_page_config(self) -> None:
        """Configure Streamlit page settings."""
        st.set_page_config(
            page_title=self.config.streamlit.page_title,
            page_icon=self.config.streamlit.page_icon,
            layout="wide",
            initial_sidebar_state="expanded",
            menu_items={
                "Get Help": "https://github.com/example/odcs-agent-guide",
                "Report a bug": "https://github.com/example/odcs-agent-guide/issues",
                "About": "ODCS Agent Guide - AI-powered DataContract creation assistant",
            },
        )

    def _initialize_session_state(self) -> None:
        """Initialize Streamlit session state variables."""
        # Core application state - only initialize if not already done
        if not hasattr(st.session_state, "initialized") or not st.session_state.initialized:
            st.session_state.initialized = True
            st.session_state.experience_level = None
            st.session_state.current_section = None
            st.session_state.datacontract = {}
            st.session_state.completed_sections = []
            st.session_state.show_welcome = True
            st.session_state.navigation_history = []
            st.session_state.chat_history = []
            st.session_state.validation_errors = []
            st.session_state.auto_save_enabled = True
            
            # UI state
            st.session_state.show_load_dialog = False
            st.session_state.show_settings_dialog = False
            st.session_state.active_tab = "form"

        # Load persisted state if available
        try:
            self.state_manager.load_state()
        except Exception as e:
            logger.warning(f"Could not load persisted state: {e}")

    def run(self) -> None:
        """Run the main Streamlit application."""
        logger.info("=== Starting Streamlit App Run ===")
        
        try:
            # Apply custom CSS for responsive design
            logger.info("Applying custom CSS...")
            self._apply_custom_css()

            # Show welcome screen if not completed
            if st.session_state.show_welcome or st.session_state.experience_level is None:
                logger.info("Rendering welcome flow...")
                self._render_welcome_flow()
            else:
                logger.info(f"Rendering main application for experience level: {st.session_state.experience_level}")
                self._render_main_application()

            # Auto-save state
            logger.debug("Auto-saving state...")
            self.state_manager.save_state()
            
            logger.info("=== Streamlit App Run Complete ===")
            
        except Exception as e:
            logger.error(f"Error during app run: {e}")
            logger.exception("Full traceback:")
            st.error(f"Application error: {e}")
            st.error("Please check the logs for more details.")

    def _apply_custom_css(self) -> None:
        """Apply custom CSS for responsive design and styling."""
        st.markdown(
            """
            <style>
            /* Reset and base styles */
            .main .block-container {
                padding-top: 2rem;
                padding-bottom: 2rem;
                max-width: 1200px;
            }
            
            /* Mobile-first responsive design */
            @media (max-width: 768px) {
                .main .block-container {
                    padding-left: 1rem;
                    padding-right: 1rem;
                    padding-top: 1rem;
                }
                
                .stSelectbox > div > div,
                .stTextInput > div > div > input,
                .stTextArea > div > div > textarea {
                    font-size: 16px; /* Prevent zoom on iOS */
                }
                
                /* Touch-optimized buttons */
                .stButton > button {
                    min-height: 44px;
                    font-size: 16px;
                }
                
                /* Collapsible sidebar on mobile */
                .css-1d391kg {
                    padding-top: 1rem;
                }
            }
            
            /* Tablet styles */
            @media (min-width: 769px) and (max-width: 1024px) {
                .main .block-container {
                    max-width: 95%;
                }
            }
            
            /* Desktop styles */
            @media (min-width: 1025px) {
                .main .block-container {
                    max-width: 1200px;
                }
            }
            
            /* Experience level cards */
            .experience-card {
                border: 2px solid #e0e0e0;
                border-radius: 12px;
                padding: 1.5rem;
                margin: 1rem 0;
                cursor: pointer;
                transition: all 0.3s ease;
                background: white;
                box-shadow: 0 2px 4px rgba(0,0,0,0.05);
            }
            
            .experience-card:hover {
                border-color: #1f77b4;
                box-shadow: 0 6px 12px rgba(0,0,0,0.15);
                transform: translateY(-3px);
            }
            
            .experience-card.selected {
                border-color: #1f77b4;
                background: linear-gradient(135deg, #f0f8ff 0%, #e6f3ff 100%);
            }
            
            /* Progress indicators */
            .progress-section {
                background: linear-gradient(135deg, #f8f9fa 0%, #e9ecef 100%);
                border-radius: 12px;
                padding: 1.5rem;
                margin: 1rem 0;
                border: 1px solid #dee2e6;
            }
            
            .progress-item {
                display: flex;
                align-items: center;
                margin: 0.75rem 0;
                padding: 0.5rem;
                border-radius: 8px;
                transition: background-color 0.2s ease;
            }
            
            .progress-item:hover {
                background-color: rgba(31, 119, 180, 0.05);
            }
            
            .progress-icon {
                margin-right: 0.75rem;
                font-size: 1.3em;
                min-width: 2rem;
            }
            
            /* Section navigation */
            .section-nav {
                background: white;
                border-radius: 12px;
                padding: 1.5rem;
                box-shadow: 0 4px 8px rgba(0,0,0,0.1);
                margin-bottom: 2rem;
                border: 1px solid #e9ecef;
            }
            
            /* Wizard steps */
            .wizard-step {
                border-left: 4px solid #e0e0e0;
                padding-left: 1.5rem;
                margin: 1.5rem 0;
                padding-top: 1rem;
                padding-bottom: 1rem;
                transition: all 0.3s ease;
            }
            
            .wizard-step.active {
                border-left-color: #1f77b4;
                background: linear-gradient(90deg, #f0f8ff 0%, transparent 100%);
                border-radius: 0 12px 12px 0;
                box-shadow: 0 2px 4px rgba(31, 119, 180, 0.1);
            }
            
            .wizard-step.completed {
                border-left-color: #28a745;
                background: linear-gradient(90deg, #f0fff4 0%, transparent 100%);
                border-radius: 0 12px 12px 0;
            }
            
            /* Help tooltips */
            .help-tooltip {
                background: linear-gradient(135deg, #fff3cd 0%, #ffeaa7 100%);
                border: 1px solid #ffeaa7;
                border-radius: 8px;
                padding: 0.75rem;
                margin: 0.75rem 0;
                font-size: 0.9em;
                box-shadow: 0 2px 4px rgba(0,0,0,0.05);
            }
            
            /* Validation feedback */
            .validation-success {
                background: linear-gradient(135deg, #d4edda 0%, #c3e6cb 100%);
                border: 1px solid #c3e6cb;
                color: #155724;
                padding: 1rem;
                border-radius: 8px;
                margin: 0.75rem 0;
                box-shadow: 0 2px 4px rgba(21, 87, 36, 0.1);
            }
            
            .validation-error {
                background: linear-gradient(135deg, #f8d7da 0%, #f5c6cb 100%);
                border: 1px solid #f5c6cb;
                color: #721c24;
                padding: 1rem;
                border-radius: 8px;
                margin: 0.75rem 0;
                box-shadow: 0 2px 4px rgba(114, 28, 36, 0.1);
            }
            
            .validation-warning {
                background: linear-gradient(135deg, #fff3cd 0%, #ffeaa7 100%);
                border: 1px solid #ffeaa7;
                color: #856404;
                padding: 1rem;
                border-radius: 8px;
                margin: 0.75rem 0;
                box-shadow: 0 2px 4px rgba(133, 100, 4, 0.1);
            }
            
            /* Form enhancements */
            .stTextInput > div > div > input:focus,
            .stTextArea > div > div > textarea:focus,
            .stSelectbox > div > div:focus-within {
                border-color: #1f77b4 !important;
                box-shadow: 0 0 0 2px rgba(31, 119, 180, 0.2) !important;
            }
            
            /* Button enhancements */
            .stButton > button {
                border-radius: 8px;
                transition: all 0.2s ease;
                font-weight: 500;
            }
            
            .stButton > button:hover {
                transform: translateY(-1px);
                box-shadow: 0 4px 8px rgba(0,0,0,0.15);
            }
            
            /* Accessibility improvements */
            .stButton > button:focus,
            .stSelectbox > div > div:focus,
            .stTextInput > div > div > input:focus,
            .stTextArea > div > div > textarea:focus {
                outline: 2px solid #1f77b4;
                outline-offset: 2px;
            }
            
            /* Dark mode support */
            @media (prefers-color-scheme: dark) {
                .experience-card {
                    background: #2d3748;
                    border-color: #4a5568;
                    color: #e2e8f0;
                }
                
                .progress-section {
                    background: #2d3748;
                    border-color: #4a5568;
                }
                
                .section-nav {
                    background: #2d3748;
                    border-color: #4a5568;
                }
            }
            
            /* Print styles */
            @media print {
                .stSidebar {
                    display: none !important;
                }
                
                .main .block-container {
                    max-width: 100% !important;
                    padding: 1rem !important;
                }
            }
            </style>
            """,
            unsafe_allow_html=True,
        )

    def _render_welcome_flow(self) -> None:
        """Render the welcome screen with immediate loading."""
        logger.info("Rendering welcome flow...")
        
        try:
            # Show welcome screen immediately - no dependencies on agent
            experience_level = render_welcome_screen()
            
            if experience_level:
                logger.info(f"Experience level selected: {experience_level}")
                st.session_state.experience_level = experience_level
                st.session_state.show_welcome = False
                st.success(f"✅ Experience level set to {experience_level.value.title()}!")
                
                # Show next steps with loading state
                st.info("**Getting ready...** Preparing your personalized ODCS experience.")
                
                logger.info("Welcome flow completed, rerunning app...")
                st.rerun()
            else:
                logger.debug("No experience level selected yet")
                
        except Exception as e:
            logger.error(f"Error in welcome flow: {e}")
            logger.exception("Full traceback:")
            st.error(f"Error in welcome screen: {e}")
            # Show fallback welcome
            st.markdown("## Welcome to ODCS Agent")
            st.markdown("Please refresh the page to try again.")

    def _render_main_application(self) -> None:
        """Render the main application interface with progressive loading."""
        # Show skeleton/loading state first
        self._render_app_skeleton()
        
        # Sidebar navigation (works without agent)
        with st.sidebar:
            self._render_sidebar()

        # Main content with tabs for different views
        tab1, tab2, tab3 = st.tabs(["📋 Form Builder", "💻 Code IDE", "💬 AI Chat"])
        
        with tab1:
            # Form-based wizard interface (works without agent initially)
            self._render_form_interface()
        
        with tab2:
            # Code IDE interface (works without agent initially)
            self._render_ide_interface()
        
        with tab3:
            # Chat interface (requires agent - will trigger lazy loading)
            self._render_chat_interface()

    def _render_app_skeleton(self) -> None:
        """Render professional app header."""
        st.markdown("""
        <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                    color: white; padding: 1.5rem 2rem; border-radius: 12px; 
                    margin-bottom: 1.5rem; box-shadow: 0 4px 12px rgba(0,0,0,0.1);">
            <h2 style="margin: 0; color: white; font-weight: 600;">ODCS Agent</h2>
            <p style="margin: 0.5rem 0 0 0; opacity: 0.95; font-size: 1.05rem;">
                AI-powered DataContract creation
            </p>
        </div>
        """, unsafe_allow_html=True)

    def _render_form_interface(self) -> None:
        """Render the form-based interface."""
        if st.session_state.current_section:
            # Render section wizard
            section_data = render_section_wizard(
                section=st.session_state.current_section,
                experience_level=st.session_state.experience_level,
                current_data=st.session_state.datacontract.get(
                    st.session_state.current_section, {}
                )
            )
            
            # Update datacontract with section data
            if section_data is not None:
                st.session_state.datacontract[st.session_state.current_section] = section_data
                
                # Mark section as completed if valid
                if (st.session_state.current_section not in st.session_state.completed_sections 
                    and self._is_section_complete(st.session_state.current_section, section_data)):
                    st.session_state.completed_sections.append(st.session_state.current_section)
        else:
            # Show overview/dashboard
            self._render_dashboard()

    def _render_ide_interface(self) -> None:
        """Render the IDE interface with progressive enhancement."""
        try:
            # Get agent if available (non-blocking)
            agent = self.agent if hasattr(self, 'agent') else st.session_state.get('agent', None)
            
            updated_contract, has_changes = render_odcs_ide(
                agent=agent,  # Can be None - IDE will handle gracefully
                current_datacontract=st.session_state.datacontract,
                experience_level=st.session_state.experience_level
            )
            
            # Update datacontract if changes were made
            if has_changes:
                st.session_state.datacontract = updated_contract
                
                # Update completed sections based on validation
                self._update_completed_sections_from_contract(updated_contract)
                
        except Exception as e:
            st.error(f"IDE error: {e}")
            # Fallback to simple editor
            st.warning("Falling back to simple editor...")
            
            updated_contract, has_changes = render_simple_ide(
                current_datacontract=st.session_state.datacontract
            )
            
            if has_changes:
                st.session_state.datacontract = updated_contract

    def _render_chat_interface(self) -> None:
        """Render the chat interface with lazy agent loading."""
        agent = self._get_or_initialize_agent()
        
        if agent is None:
            # Show placeholder while agent loads
            st.markdown("### 💬 AI Agent Chat")
            st.info("🤖 **AI Agent is initializing...** Chat will be available once the agent is ready.")
            
            # Show some helpful info while waiting
            st.markdown("""
            **While you wait, you can:**
            - ✏️ Use the **Form Builder** tab to start creating your DataContract
            - 🛠️ Use the **Code IDE** tab to write YAML/JSON directly
            - 📋 Navigate through sections in the sidebar
            
            The AI agent provides intelligent assistance, validation, and suggestions.
            """)
            return
        
        # Agent is ready, render full chat interface
        render_chat_interface(
            agent=agent,
            current_section=st.session_state.current_section,
            current_data=st.session_state.datacontract.get(
                st.session_state.current_section, {}
            ) if st.session_state.current_section else None,
            experience_level=st.session_state.experience_level
        )

    def _render_sidebar(self) -> None:
        """Render professional sidebar with clear hierarchy."""
        st.title("ODCS Guide")
        
        # Experience level indicator with clean styling
        level_emoji = {
            ExperienceLevel.BEGINNER: "🌱",
            ExperienceLevel.INTERMEDIATE: "🌿", 
            ExperienceLevel.ADVANCED: "🌳"
        }
        
        level_name = (
            st.session_state.experience_level.value.title() 
            if st.session_state.experience_level 
            else "Not Set"
        )
        
        st.markdown(
            f"<div style='padding: 12px; background: #f8f9fa; border-radius: 8px; "
            f"margin-bottom: 1rem; border-left: 4px solid #667eea;'>"
            f"<strong>Experience Level</strong><br>"
            f"{level_emoji.get(st.session_state.experience_level, '❓')} {level_name}"
            f"</div>",
            unsafe_allow_html=True
        )
        
        # Progress tracker
        render_progress_tracker(
            completed_sections=st.session_state.completed_sections,
            current_section=st.session_state.current_section,
            experience_level=st.session_state.experience_level
        )
        
        st.divider()
        
        # Navigation
        selected_section = render_navigation(
            current_section=st.session_state.current_section,
            completed_sections=st.session_state.completed_sections,
            experience_level=st.session_state.experience_level
        )
        
        if selected_section != st.session_state.current_section:
            st.session_state.current_section = selected_section
            st.rerun()
        
        st.divider()
        
        # Quick actions
        self._render_quick_actions()
        
        st.divider()
        
        # Chat controls
        render_chat_sidebar()

    def _render_main_content(self) -> None:
        """Render the main content area."""
        if st.session_state.current_section:
            # Render section wizard
            section_data = render_section_wizard(
                section=st.session_state.current_section,
                experience_level=st.session_state.experience_level,
                current_data=st.session_state.datacontract.get(
                    st.session_state.current_section, {}
                )
            )
            
            # Update datacontract with section data
            if section_data is not None:
                st.session_state.datacontract[st.session_state.current_section] = section_data
                
                # Mark section as completed if valid
                if (st.session_state.current_section not in st.session_state.completed_sections 
                    and self._is_section_complete(st.session_state.current_section, section_data)):
                    st.session_state.completed_sections.append(st.session_state.current_section)
        else:
            # Show overview/dashboard
            self._render_dashboard()

    def _render_help_panel(self) -> None:
        """Render the contextual help panel."""
        st.markdown("### 💡 Help & Tips")
        
        if st.session_state.current_section:
            section_help = self._get_section_help(st.session_state.current_section)
            st.markdown(section_help)
        else:
            st.markdown(
                """
                **Getting Started:**
                
                1. Select a section from the sidebar to begin
                2. Follow the step-by-step wizard
                3. Use the help tooltips for guidance
                4. Your progress is automatically saved
                
                **Need Help?**
                - Hover over field labels for descriptions
                - Check the validation messages
                - Use the examples provided
                """
            )

    def _render_quick_actions(self) -> None:
        """Render professional quick action buttons."""
        st.markdown("### Quick Actions")
        
        col1, col2 = st.columns(2, gap="small")
        
        with col1:
            if st.button("💾 Save", use_container_width=True):
                self.state_manager.save_state()
                st.success("Saved")
        
        with col2:
            if st.button("🔄 Reset", use_container_width=True):
                if st.session_state.get("confirm_reset", False):
                    self._reset_application()
                    st.session_state.confirm_reset = False
                    st.rerun()
                else:
                    st.session_state.confirm_reset = True
                    st.warning("Click again to confirm")
        
        # Export options
        if st.session_state.completed_sections:
            st.markdown("### Export")
            
            col1, col2 = st.columns(2, gap="small")
            with col1:
                if st.button("JSON", use_container_width=True):
                    self._export_datacontract("json")
            
            with col2:
                if st.button("YAML", use_container_width=True):
                    self._export_datacontract("yaml")

    def _render_dashboard(self) -> None:
        """Render the main dashboard/overview."""
        st.title("🏠 ODCS DataContract Builder")
        
        # Welcome message based on experience level
        if st.session_state.experience_level == ExperienceLevel.BEGINNER:
            st.markdown(
                """
                Welcome to the ODCS DataContract Builder! 🎉
                
                This tool will guide you step-by-step through creating a complete ODCS DataContract.
                Don't worry if you're new to this - we'll explain everything along the way.
                
                **What you'll create:**
                - Contract metadata (basic information)
                - Scheduling configuration (when and how often to run)
                - Technical ingestion (how to extract data)
                - Functional ingestion (how to transform and store data)
                - Data quality rules (optional)
                """
            )
        elif st.session_state.experience_level == ExperienceLevel.INTERMEDIATE:
            st.markdown(
                """
                Welcome back! 👋
                
                You can navigate directly to any section or follow the guided workflow.
                The interface will provide contextual help and validation as you work.
                """
            )
        else:  # Advanced
            st.markdown(
                """
                Advanced Mode Active 🚀
                
                All sections and advanced options are available. 
                You can work in any order and access detailed configuration options.
                """
            )
        
        # Progress overview
        if st.session_state.completed_sections:
            st.markdown("### 📊 Progress Overview")
            
            total_sections = len(ODCSSection)
            completed_count = len(st.session_state.completed_sections)
            progress = completed_count / total_sections
            
            st.progress(progress)
            st.markdown(f"**{completed_count}/{total_sections}** sections completed")
            
            # Show completed sections
            for section in st.session_state.completed_sections:
                st.success(f"✅ {section.replace('_', ' ').title()}")
        
        # Next steps
        st.markdown("### 🎯 Next Steps")
        
        if not st.session_state.completed_sections:
            st.info("👈 Start by selecting **Metadata** from the sidebar to begin creating your DataContract.")
        else:
            # Suggest next section
            all_sections = list(ODCSSection)
            remaining_sections = [s for s in all_sections if s not in st.session_state.completed_sections]
            
            if remaining_sections:
                next_section = remaining_sections[0]
                st.info(f"Continue with **{next_section.replace('_', ' ').title()}** from the sidebar.")
            else:
                st.success("✅ All sections completed! You can now export your DataContract.")

    def _get_section_help(self, section: str) -> str:
        """Get contextual help for a specific section."""
        help_content = {
            ODCSSection.METADATA: """
                **Contract Metadata** defines the basic information about your DataContract:
                
                - **ID**: Unique identifier for your contract
                - **Version**: Semantic version (e.g., 1.0.0)
                - **Owner**: Team responsible for this contract
                - **Contact**: Email for support and questions
                - **Description**: What this contract is for
                """,
            ODCSSection.SCHEDULING: """
                **Scheduling Configuration** defines when and how your data pipeline runs:
                
                - **Scheduler**: Tool used for orchestration (e.g., Airflow)
                - **Schedule**: Frequency and timing
                - **Dependencies**: What must complete before this runs
                - **Timeout**: Maximum execution time
                """,
            ODCSSection.TECHNICAL_INGESTION: """
                **Technical Ingestion** defines how to extract data from source systems:
                
                - **Source**: Connection details for source system
                - **Target**: Where to store the extracted data
                - **Environment**: Configuration for different environments
                """,
            ODCSSection.FUNCTIONAL_INGESTION: """
                **Functional Ingestion** defines how to transform and store data:
                
                - **Ingestion Type**: snapshot, accumulation, or consolidation
                - **Ingestion Mode**: full or incremental
                - **Target**: Final destination for processed data
                - **Anonymization**: Privacy protection rules
                """,
            ODCSSection.ANONYMIZATION: """
                **Anonymization Configuration** protects sensitive data:
                
                - **Methods**: Hashing, masking, or other techniques
                - **Field Selection**: Which fields need protection
                - **Conflict Detection**: Ensure anonymization doesn't break functionality
                """
        }
        
        return help_content.get(section, "No help available for this section.")

    def _update_completed_sections_from_contract(self, contract: Dict[str, Any]) -> None:
        """Update completed sections based on contract validation."""
        completed = []
        
        for section in ["metadata", "scheduling", "technical_ingestion", "functional_ingestion", "anonymization"]:
            if section in contract and contract[section]:
                if self._is_section_complete(section, contract[section]):
                    completed.append(section)
        
        st.session_state.completed_sections = completed

    def _is_section_complete(self, section: str, data: Dict[str, Any]) -> bool:
        """Check if a section has the minimum required data.
        
        :param section: Section name to check
        :param data: Section data dictionary
        :returns: True if section has all required fields filled
        """
        # If no data at all, section is incomplete
        if not data:
            return False
        
        # Basic completeness check - can be enhanced with proper validation
        required_fields = {
            ODCSSection.METADATA: ["id", "version", "owner", "contact"],
            ODCSSection.SCHEDULING: ["scheduler", "schedule_frequency"],
            ODCSSection.TECHNICAL_INGESTION: ["source_type", "source_host", "target_type", "target_path"],
            ODCSSection.FUNCTIONAL_INGESTION: ["ingestion_type", "ingestion_mode", "output_format", "output_path"],
            ODCSSection.ANONYMIZATION: ["enable_anonymization"]  # Optional section, but needs explicit choice
        }
        
        section_required = required_fields.get(section, [])
        
        # If section not in required_fields dict, it's incomplete
        if not section_required:
            return False
        
        # Check all required fields are present and non-empty
        return all(field in data and data[field] for field in section_required)

    def _export_datacontract(self, format_type: str) -> None:
        """Export the current DataContract."""
        if format_type == "json":
            content = json.dumps(st.session_state.datacontract, indent=2)
            filename = "datacontract.json"
            mime_type = "application/json"
        else:  # yaml
            import yaml
            content = yaml.dump(st.session_state.datacontract, default_flow_style=False)
            filename = "datacontract.yaml"
            mime_type = "text/yaml"
        
        st.download_button(
            label=f"Download {format_type.upper()}",
            data=content,
            file_name=filename,
            mime=mime_type
        )

    def _reset_application(self) -> None:
        """Reset the application to initial state."""
        st.session_state.clear()
        self.state_manager.clear_state()


def main():
    """Main entry point for the Streamlit application."""
    app = ODCSStreamlitApp()
    app.run()


if __name__ == "__main__":
    main()