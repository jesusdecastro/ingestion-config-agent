"""
Professional IDE editor component with split-pane layout and AI chat.

Provides YAML/JSON editing with live validation and persistent AI assistant.
"""

import json
import logging
from datetime import datetime
from typing import Any, Dict, Optional

import streamlit as st
import yaml

logger = logging.getLogger(__name__)


def render_ide_editor(
    session_data: Dict[str, Any],
    agent: Any
) -> Optional[Dict[str, Any]]:
    """
    Render professional split-pane IDE editor with AI chat.

    :param session_data: Current session data
    :param agent: AI agent instance
    :returns: Action dictionary or None
    """
    # Top toolbar
    action = _render_top_toolbar(session_data)
    if action:
        return action

    # Main layout: editor (65%) + chat (35%)
    editor_col, chat_col = st.columns([65, 35], gap="medium")

    with editor_col:
        _render_editor_pane(session_data)

    with chat_col:
        _render_chat_pane(session_data, agent)

    return None


def _render_editor_pane(session_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    """
    Render editor pane with split view (editor + validation).

    :param session_data: Current session data
    :returns: Action dictionary or None
    """
    # Top bar with session info and actions
    action = _render_editor_toolbar(session_data)
    if action:
        return action

    # Editor section
    st.markdown("### Editor")

    # Format selector
    col1, col2, col3 = st.columns([2, 1, 1])

    with col1:
        current_format = session_data.get("format", "yaml")
        format_option = st.selectbox(
            "Format",
            options=["yaml", "json"],
            index=0 if current_format == "yaml" else 1,
            key="format_selector"
        )

    with col2:
        if st.button("💾 Save", use_container_width=True):
            st.session_state.manual_save = True

    with col3:
        if st.button("✓ Validate", use_container_width=True):
            st.session_state.trigger_validation = True

    # Get current content
    current_content = session_data.get("content", "")

    # Handle format conversion
    if format_option != session_data.get("format"):
        current_content = _convert_format(
            current_content,
            session_data.get("format", "yaml"),
            format_option
        )
        session_data["format"] = format_option

    # Code editor
    updated_content = st.text_area(
        "Contract Content",
        value=current_content,
        height=500,
        key="code_editor",
        label_visibility="collapsed"
    )

    # Update session content if changed
    if updated_content != current_content:
        session_data["content"] = updated_content
        session_data["has_unsaved_changes"] = True
        st.caption("⚠ Unsaved changes")

    # Validation section
    st.markdown("---")
    st.markdown("### Validation")

    # Live validation if enabled
    if (st.session_state.get("live_validation", True) or
        st.session_state.get("trigger_validation")):
        _render_validation_panel(updated_content, format_option)
        st.session_state.trigger_validation = False
    else:
        st.info("Live validation disabled. Click 'Validate' to check.")

    return None


def _render_editor_toolbar(
    session_data: Dict[str, Any]
) -> Optional[Dict[str, Any]]:
    """
    Render editor toolbar with session info.

    :param session_data: Current session data
    :returns: Action dictionary or None
    """
    col1, col2, col3, col4 = st.columns([3, 1, 1, 1])

    with col1:
        session_name = session_data.get("name", "Untitled Session")
        st.markdown(f"**{session_name}**")
        last_saved = session_data.get("last_saved", "Never")
        st.caption(f"Last saved: {last_saved}")

    with col2:
        completion = session_data.get("completion_percentage", 0)
        st.metric("Progress", f"{completion}%")

    with col3:
        if st.button("📤 Export"):
            st.session_state.show_export_dialog = True

    with col4:
        if st.button("✕ Close"):
            return {"action": "close_session"}

    st.markdown("---")
    return None


def _render_validation_panel(content: str, format_type: str) -> None:
    """
    Render validation panel with errors and warnings.

    :param content: Contract content to validate
    :param format_type: Content format (yaml/json)
    """
    if not content.strip():
        st.info("Editor is empty. Start typing or load a template.")
        return

    # Parse content
    try:
        if format_type == "yaml":
            data = yaml.safe_load(content)
        else:
            data = json.loads(content)

        if not data:
            st.warning("Content is empty or invalid")
            return

        # Validate structure
        errors, warnings = _validate_contract_structure(data)

        # Display results
        if not errors and not warnings:
            st.success("✅ Contract is valid")
        else:
            if errors:
                st.error(f"❌ {len(errors)} error(s) found")
                for error in errors:
                    st.markdown(f"- **{error['field']}**: {error['message']}")

            if warnings:
                st.warning(f"⚠️ {len(warnings)} warning(s)")
                for warning in warnings:
                    st.markdown(f"- **{warning['field']}**: {warning['message']}")

    except yaml.YAMLError as e:
        st.error(f"❌ YAML parsing error: {e}")
    except json.JSONDecodeError as e:
        st.error(f"❌ JSON parsing error: {e}")
    except Exception as e:
        st.error(f"❌ Validation error: {e}")


def _validate_contract_structure(data: Dict[str, Any]) -> tuple:
    """
    Validate contract structure and return errors/warnings.

    :param data: Parsed contract data
    :returns: Tuple of (errors, warnings)
    """
    errors = []
    warnings = []

    # Check required top-level fields
    required_fields = ["apiVersion", "kind", "metadata"]
    for field in required_fields:
        if field not in data:
            errors.append({
                "field": field,
                "message": "Required field is missing"
            })

    # Check metadata
    if "metadata" in data:
        metadata = data["metadata"]
        required_metadata = ["id", "version", "owner"]
        for field in required_metadata:
            if field not in metadata:
                errors.append({
                    "field": f"metadata.{field}",
                    "message": "Required metadata field is missing"
                })

    # Check for common sections
    optional_sections = ["scheduling", "source", "target", "ingestion"]
    missing_sections = [s for s in optional_sections if s not in data]

    if missing_sections:
        warnings.append({
            "field": "sections",
            "message": f"Optional sections not defined: {', '.join(missing_sections)}"
        })

    return errors, warnings


def _convert_format(content: str, from_format: str, to_format: str) -> str:
    """
    Convert content between YAML and JSON formats.

    :param content: Content to convert
    :param from_format: Source format
    :param to_format: Target format
    :returns: Converted content
    """
    if not content.strip():
        return content

    try:
        # Parse from source format
        if from_format == "yaml":
            data = yaml.safe_load(content)
        else:
            data = json.loads(content)

        # Convert to target format
        if to_format == "yaml":
            return yaml.dump(data, default_flow_style=False, sort_keys=False)

        return json.dumps(data, indent=2)

    except Exception as e:
        logger.error("Format conversion failed: %s", e)
        st.error(f"Failed to convert format: {e}")
        return content


def _render_chat_pane(session_data: Dict[str, Any], agent: Any) -> None:
    """Render persistent AI chat assistant pane.

    :param session_data: Current session data
    :param agent: AI agent instance
    """
    st.markdown("### AI Assistant")

    # Show agent status
    agent_status = st.session_state.get("agent_status", "not_started")

    if agent_status == "initializing":
        # Centered loading container with professional styling
        st.markdown(
            """
            <style>
            .loading-container {
                display: flex;
                flex-direction: column;
                align-items: center;
                justify-content: center;
                padding: 3rem 2rem;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                border-radius: 12px;
                margin: 2rem 0;
                box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
            }
            .loading-title {
                color: white;
                font-size: 1.5rem;
                font-weight: 600;
                margin-bottom: 1rem;
                text-align: center;
            }
            .loading-subtitle {
                color: rgba(255, 255, 255, 0.9);
                font-size: 0.95rem;
                text-align: center;
                margin-bottom: 1.5rem;
            }
            .loading-dots {
                display: flex;
                gap: 0.5rem;
                margin-top: 1rem;
            }
            .loading-dot {
                width: 12px;
                height: 12px;
                border-radius: 50%;
                background-color: white;
                animation: pulse 1.5s ease-in-out infinite;
            }
            .loading-dot:nth-child(2) {
                animation-delay: 0.2s;
            }
            .loading-dot:nth-child(3) {
                animation-delay: 0.4s;
            }
            @keyframes pulse {
                0%, 100% {
                    opacity: 0.3;
                    transform: scale(0.8);
                }
                50% {
                    opacity: 1;
                    transform: scale(1.2);
                }
            }
            </style>
            <div class="loading-container">
                <div class="loading-title">Connecting to AI Agent</div>
                <div class="loading-subtitle">
                    Initializing AWS Bedrock connection
                </div>
                <div class="loading-dots">
                    <div class="loading-dot"></div>
                    <div class="loading-dot"></div>
                    <div class="loading-dot"></div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    elif agent_status == "failed":
    elif agent_status == "failed":
        error_msg = st.session_state.get("agent_error", "Unknown error")
        if "aws sso login" in error_msg.lower():
            st.error(f"⚠️ AWS Authentication Required\n\n{error_msg}")
        elif "expired" in error_msg.lower() or "invalid" in error_msg.lower():
            st.error(
                "⚠️ AWS Session Expired\n\n"
                "Your AWS SSO session has expired. Please run:\n\n"
                "```bash\naws sso login --profile GR_Data\n```\n\n"
                "Then refresh this page."
            )
        else:
            st.error(f"⚠️ AI Agent Unavailable\n\n{error_msg}")

        if st.button("Retry Connection", type="secondary", use_container_width=True):
            st.session_state.agent_status = "not_started"
            st.session_state.agent_init_failed = False
            st.rerun()
    elif agent_status == "ready":
        st.success("✅ AI Agent Connected")

    # Chat history container
    chat_container = st.container()

    # Get chat history from session
    chat_history = session_data.get("chat_history", [])

    # Display chat history
    with chat_container:
        if not chat_history:
            if agent_status == "ready":
                st.info("Ask me anything about ODCS contracts!")
            elif agent_status == "initializing":
                st.info("AI Agent is connecting...")
            else:
                st.info("AI features unavailable. You can still edit your contract.")
        else:
            for message in chat_history[-10:]:  # Show last 10 messages
                role = message.get("role", "user")
                content = message.get("content", "")

                if role == "user":
                    st.markdown(f"**You:** {content}")
                else:
                    st.markdown(f"**AI:** {content}")

                st.markdown("---")

    # Quick actions - only enabled when agent is ready
    st.markdown("#### Quick Actions")
    
    actions_disabled = agent_status != "ready"

    col1, col2 = st.columns(2)

    with col1:
        if st.button("💡 Suggest", use_container_width=True, disabled=actions_disabled):
            _handle_quick_action("suggest", session_data, agent)

    with col2:
        if st.button("📝 Explain", use_container_width=True, disabled=actions_disabled):
            _handle_quick_action("explain", session_data, agent)

    col1, col2 = st.columns(2)

    with col1:
        if st.button("✨ Complete", use_container_width=True, disabled=actions_disabled):
            _handle_quick_action("complete", session_data, agent)

    with col2:
        if st.button("🔍 Review", use_container_width=True, disabled=actions_disabled):
            _handle_quick_action("review", session_data, agent)

    # Chat input - use form to avoid state modification issues
    st.markdown("---")

    with st.form(key="chat_form", clear_on_submit=True):
        user_input = st.text_area(
            "Ask a question",
            height=100,
            placeholder="How do I configure scheduling?" if agent_status == "ready" else "AI Agent connecting...",
            key="chat_input",
            disabled=actions_disabled
        )

        submitted = st.form_submit_button(
            "Send", 
            type="primary", 
            use_container_width=True,
            disabled=actions_disabled
        )
        
        if submitted and user_input.strip():
            _handle_chat_message(user_input, session_data, agent)
            st.rerun()


def _handle_quick_action(
    action: str,
    session_data: Dict[str, Any],
    agent: Any
) -> None:
    """
    Handle quick action button clicks.

    :param action: Action type
    :param session_data: Current session data
    :param agent: AI agent instance
    """
    prompts = {
        "suggest": "What should I work on next in this contract?",
        "explain": "Explain the current section I'm working on",
        "complete": "Help me complete the current section",
        "review": "Review my contract and suggest improvements"
    }

    prompt = prompts.get(action, "")
    if prompt:
        _handle_chat_message(prompt, session_data, agent)


def _handle_chat_message(
    message: str,
    session_data: Dict[str, Any],
    agent: Any
) -> None:
    """
    Handle chat message and get AI response.

    :param message: User message
    :param session_data: Current session data
    :param agent: AI agent instance
    """
    # Add user message to history
    if "chat_history" not in session_data:
        session_data["chat_history"] = []

    session_data["chat_history"].append({
        "role": "user",
        "content": message,
        "timestamp": datetime.now().isoformat()
    })

    # Get AI response
    try:
        if agent:
            # Get current contract content for context
            current_content = session_data.get("content", "")

            # Build context
            context = {
                "datacontract": current_content,
                "current_section": session_data.get("current_section"),
                "format": session_data.get("format", "yaml")
            }

            # Get response from agent using correct method
            agent_response = agent.process_user_input(message, context)

            # Add AI response to history
            session_data["chat_history"].append({
                "role": "assistant",
                "content": agent_response.message,
                "timestamp": datetime.now().isoformat()
            })
        else:
            # Fallback if agent not available
            session_data["chat_history"].append({
                "role": "assistant",
                "content": "AI agent is initializing. Please try again in a moment.",
                "timestamp": datetime.now().isoformat()
            })

    except Exception as e:
        logger.error("Chat error: %s", e)
        session_data["chat_history"].append({
            "role": "assistant",
            "content": f"Sorry, I encountered an error: {e}",
            "timestamp": datetime.now().isoformat()
        })

    # Clear input
    st.session_state.chat_input = ""
