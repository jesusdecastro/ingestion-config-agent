"""
Native Streamlit chat component using st.chat_message and st.chat_input.

Professional chat interface following Streamlit best practices and 2025 UX standards.
"""

import asyncio
import logging
from datetime import datetime
from typing import Any, Dict
import yaml
import json

import streamlit as st

logger = logging.getLogger(__name__)


def _parse_editor_content(content: str, content_format: str) -> Dict[str, Any]:
    """
    Parse editor content from YAML/JSON string to dictionary.
    
    :param content: Raw content string
    :param content_format: Format type ('yaml' or 'json')
    :returns: Parsed dictionary or empty dict if parsing fails
    """
    if not content or not content.strip():
        return {}
    
    try:
        if content_format == "json":
            return json.loads(content)
        else:  # yaml
            return yaml.safe_load(content) or {}
    except (yaml.YAMLError, json.JSONDecodeError) as e:
        logger.warning(f"Failed to parse {content_format} content: {e}")
        return {"_parse_error": str(e), "_raw_content": content}


def render_native_chat(
    session_data: Dict[str, Any],
    agent: Any,
    agent_status: str
) -> None:
    """
    Render professional chat interface using Streamlit native components.

    :param session_data: Current session data
    :param agent: AI agent instance
    :param agent_status: Agent status
    """
    # Initialize chat history in session state
    if "chat_history" not in session_data:
        session_data["chat_history"] = []

    # Compact chat header
    st.markdown(
        """
        <div style="
            background: linear-gradient(90deg, #EC0000 0%, #C00000 100%);
            color: white;
            padding: 0.6rem 1rem;
            border-radius: 6px;
            margin-bottom: 0.5rem;
            font-weight: 600;
            font-size: 0.95rem;
            text-align: center;
        ">
            AI Assistant
        </div>
        """,
        unsafe_allow_html=True
    )

    # Status indicator
    _render_status_indicator(agent_status)

    # Chat messages container with proper scrolling
    chat_container = st.container(height=450)

    with chat_container:
        # Render all messages
        if session_data["chat_history"]:
            for message in session_data["chat_history"]:
                _render_chat_message(message)
        else:
            # Show empty state if no messages
            _render_empty_state(agent_status)
        
        # Process pending message if exists (INSIDE container)
        if st.session_state.get("processing_message") and agent:
            pending_msg = st.session_state.get("pending_message")
            if pending_msg:
                _process_message_in_container(pending_msg, session_data, agent)
                # Clear processing flag
                st.session_state.processing_message = False
                st.session_state.pending_message = None

    # Show pending approval UI if exists (OUTSIDE container, below chat)
    if st.session_state.get("pending_approval"):
        approval_data = st.session_state.pending_approval
        _render_pending_changes_approval(
            session_data,
            approval_data["new_content"],
            approval_data["reason"],
            approval_data["original_content"]
        )

    # Chat input at bottom (native Streamlit component, auto-pinned)
    _render_chat_input(session_data, agent, agent_status)


def _render_status_indicator(agent_status: str) -> None:
    """Render agent status indicator."""
    status_config = {
        "ready": ("✅", "Connected", "success"),
        "initializing": ("⏳", "Connecting...", "info"),
        "failed": ("❌", "Disconnected", "error"),
        "not_started": ("⏳", "Starting...", "info")
    }

    icon, text, status_type = status_config.get(
        agent_status, ("⏳", "Unknown", "info")
    )

    # Use Streamlit's native status component
    if status_type == "success":
        st.success(f"{icon} {text}", icon="✅")
    elif status_type == "error":
        st.error(f"{icon} {text}", icon="❌")
        if st.button("Retry Connection", key="retry_connection"):
            st.session_state.agent_status = "not_started"
            st.rerun()
    else:
        st.info(f"{icon} {text}", icon="⏳")


def _render_chat_message(message: Dict[str, Any]) -> None:
    """Render a single chat message using st.chat_message."""
    role = message.get("role", "user")
    content = message.get("content", "")
    timestamp = message.get("timestamp", "")

    # Format timestamp
    try:
        dt = datetime.fromisoformat(timestamp)
        time_str = dt.strftime("%H:%M")
    except (ValueError, TypeError):
        time_str = ""

    # Use native chat_message with avatar
    avatar = "🧑‍💻" if role == "user" else "🤖"

    with st.chat_message(role, avatar=avatar):
        st.markdown(content)
        if time_str:
            st.caption(f"{time_str}")


def _render_empty_state(agent_status: str) -> None:
    """Render clean empty state when no messages exist."""
    if agent_status == "ready":
        st.markdown(
            """
            <div style="
                text-align: center;
                padding: 2rem 1rem;
                background: linear-gradient(135deg, #f8f9fa 0%, #e9ecef 100%);
                border-radius: 8px;
                border: 2px dashed #EC0000;
                margin: 1rem 0;
            ">
                <div style="font-size: 1.1rem; font-weight: 600; color: #EC0000; margin-bottom: 0.75rem;">
                    Start a Conversation
                </div>
                <div style="color: #666; font-size: 0.9rem; line-height: 1.5; margin-bottom: 1rem;">
                    Ask me about ODCS DataContracts.<br>
                    I can help you create, validate, and improve contracts.
                </div>
                <div style="padding: 0.75rem; background: white; border-radius: 6px; text-align: left;">
                    <div style="font-weight: 600; margin-bottom: 0.5rem; color: #333; font-size: 0.85rem;">
                        Try asking:
                    </div>
                    <div style="color: #666; font-size: 0.8rem; line-height: 1.6;">
                        • "Add a description field to metadata"<br>
                        • "Validate my current contract"<br>
                        • "What fields are required?"<br>
                        • "Show me a quality rule example"
                    </div>
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )
    elif agent_status == "initializing":
        st.info("Connecting to AI Assistant...")
    else:
        st.warning("AI Assistant unavailable. Editor remains functional.")


def _render_chat_controls(session_data: Dict[str, Any], agent_status: str) -> None:
    """Render chat control buttons."""
    col1, col2, col3 = st.columns([2, 1, 1])

    with col1:
        # Regenerate button
        chat_history = session_data.get("chat_history", [])
        if len(chat_history) >= 2 and chat_history[-1]["role"] == "assistant":
            if st.button("🔄 Regenerate", disabled=(agent_status != "ready")):
                _handle_regenerate(session_data)

    with col2:
        # Clear history button
        if st.button("🗑️ Clear", disabled=(agent_status != "ready")):
            session_data["chat_history"] = []
            st.rerun()

    with col3:
        # Settings button
        if st.button("⚙️ Settings", disabled=(agent_status != "ready")):
            st.session_state.show_chat_settings = not st.session_state.get(
                "show_chat_settings", False
            )
            st.rerun()

    # Settings panel
    if st.session_state.get("show_chat_settings"):
        _render_settings_panel()


def _render_settings_panel() -> None:
    """Render chat settings panel."""
    with st.expander("Chat Settings", expanded=True):
        st.markdown("#### Preferences")

        # Language preference
        language = st.selectbox(
            "Language",
            options=["Auto-detect", "English", "Español", "Français"],
            index=0,
            help="Choose your preferred language for AI responses"
        )

        # Show thinking process
        show_thinking = st.checkbox(
            "Show thinking process",
            value=True,
            help="Display what the AI is doing while processing"
        )

        # Response style
        response_style = st.selectbox(
            "Response Style",
            options=["Balanced", "Concise", "Detailed"],
            index=0,
            help="How verbose should the AI responses be?"
        )

        # Save settings
        col1, col2 = st.columns(2)
        with col1:
            if st.button("Save", type="primary", use_container_width=True):
                st.session_state.chat_language = language
                st.session_state.chat_show_thinking = show_thinking
                st.session_state.chat_response_style = response_style
                st.session_state.show_chat_settings = False
                st.success("Settings saved!")
                st.rerun()

        with col2:
            if st.button("Cancel", use_container_width=True):
                st.session_state.show_chat_settings = False
                st.rerun()


def _render_chat_input(
    session_data: Dict[str, Any],
    agent: Any,
    agent_status: str
) -> None:
    """Render chat input using native st.chat_input."""
    disabled = agent_status != "ready"

    # Check for regenerate request
    regenerate_msg = st.session_state.pop("regenerate_message", None)

    # Native chat input (automatically pinned to bottom)
    prompt = st.chat_input(
        "Type your message..." if not disabled else "Connecting to AI...",
        disabled=disabled,
        key="chat_input_native"
    )

    # Handle regenerate or new message
    if regenerate_msg:
        _handle_message(regenerate_msg, session_data, agent)
    elif prompt:
        _handle_message(prompt, session_data, agent)


def _handle_regenerate(session_data: Dict[str, Any]) -> None:
    """Handle regenerate button click."""
    chat_history = session_data.get("chat_history", [])

    # Find last user message
    last_user_msg = None
    for i in range(len(chat_history) - 1, -1, -1):
        if chat_history[i]["role"] == "user":
            last_user_msg = chat_history[i]["content"]
            break

    if last_user_msg:
        # Remove last assistant message
        chat_history.pop()
        # Trigger regeneration
        st.session_state.regenerate_message = last_user_msg
        st.rerun()


def _handle_message(
    message: str,
    session_data: Dict[str, Any],
    agent: Any
) -> None:
    """Handle new chat message submission."""
    if not message.strip():
        return

    # Add user message to history
    session_data["chat_history"].append({
        "role": "user",
        "content": message,
        "timestamp": datetime.now().isoformat()
    })

    # Store message for processing in next render
    st.session_state.pending_message = message
    st.session_state.processing_message = True
    
    st.rerun()


def _process_message_in_container(
    message: str,
    session_data: Dict[str, Any],
    agent: Any
) -> None:
    """Process message and render response INSIDE chat container."""
    try:
        if agent and hasattr(agent, 'process_user_input_stream'):
            # Use streaming if available
            _handle_streaming_in_container(message, session_data, agent)
        else:
            # Fallback to non-streaming
            _handle_non_streaming_in_container(message, session_data, agent)
    except Exception as e:
        logger.error("Error processing message: %s", e)
        session_data["chat_history"].append({
            "role": "assistant",
            "content": f"Error: {str(e)}",
            "timestamp": datetime.now().isoformat()
        })


def _handle_streaming_in_container(
    message: str,
    session_data: Dict[str, Any],
    agent: Any
) -> None:
    """Handle streaming agent response INSIDE container."""
    # Prepare context with parsed content
    current_content = session_data.get("content", "")
    content_format = session_data.get("format", "yaml")
    
    # Parse YAML/JSON content for agent context
    parsed_content = _parse_editor_content(current_content, content_format)
    
    context = {
        "datacontract": parsed_content,
        "datacontract_raw": current_content,
        "current_section": session_data.get("current_section"),
        "format": content_format,
        "session_id": session_data.get("id")
    }

    # Create placeholders for streaming INSIDE chat_message
    with st.chat_message("assistant", avatar="🤖"):
        response_placeholder = st.empty()
        thinking_placeholder = st.empty()

        # Stream response
        full_response = ""
        thoughts = []
        modified_content = None
        modification_reason = None
        current_tool = None

        try:
            # Get or create event loop
            try:
                loop = asyncio.get_event_loop()
            except RuntimeError:
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)

            # Run streaming
            async def stream():
                nonlocal full_response, thoughts, modified_content, modification_reason, current_tool

                async for event in agent.process_user_input_stream(message, context):
                    # Handle tool usage
                    if "current_tool_use" in event and event["current_tool_use"].get("name"):
                        tool_name = event["current_tool_use"].get("name")
                        
                        if tool_name != current_tool:
                            current_tool = tool_name
                            tool_display = _get_tool_display_name(tool_name)
                            
                            if thoughts and thoughts[-1].startswith("⏳"):
                                thoughts[-1] = thoughts[-1].replace("⏳", "✓")
                            
                            thoughts.append(f"⏳ {tool_display}...")

                            if st.session_state.get("chat_show_thinking", True):
                                thinking_placeholder.info("\n".join(thoughts))

                    # Handle text streaming
                    if "data" in event:
                        full_response += event["data"]
                        response_placeholder.markdown(full_response + "▌")

                    # Handle completion
                    if event.get("type") == "complete":
                        if thoughts and thoughts[-1].startswith("⏳"):
                            thoughts[-1] = thoughts[-1].replace("⏳", "✓")
                            if st.session_state.get("chat_show_thinking", True):
                                thinking_placeholder.success("\n".join(thoughts))

                        # Get modified content
                        if event.get("modified_content"):
                            modified_content = event["modified_content"]
                            modification_reason = event.get("modification_reason", "Content updated")

                # Remove cursor
                response_placeholder.markdown(full_response)

                # Clear thinking after delay
                await asyncio.sleep(2)
                thinking_placeholder.empty()

            loop.run_until_complete(stream())

        except Exception as e:
            logger.error("Streaming error: %s", e)
            full_response = f"Error during streaming: {str(e)}"
            response_placeholder.error(full_response)

        # Add to history
        session_data["chat_history"].append({
            "role": "assistant",
            "content": full_response,
            "timestamp": datetime.now().isoformat()
        })

        # Store pending approval in session state for next render
        if modified_content:
            st.session_state.pending_approval = {
                "new_content": modified_content,
                "reason": modification_reason,
                "original_content": current_content
            }


def _handle_non_streaming_in_container(
    message: str,
    session_data: Dict[str, Any],
    agent: Any
) -> None:
    """Handle non-streaming agent response INSIDE container."""
    # Prepare context with parsed content
    current_content = session_data.get("content", "")
    content_format = session_data.get("format", "yaml")
    
    parsed_content = _parse_editor_content(current_content, content_format)
    
    context = {
        "datacontract": parsed_content,
        "datacontract_raw": current_content,
        "current_section": session_data.get("current_section"),
        "format": content_format,
        "session_id": session_data.get("id")
    }

    # Show thinking indicator
    with st.chat_message("assistant", avatar="🤖"):
        with st.spinner("Processing..."):
            if agent:
                agent_response = agent.process_user_input(message, context)
                response_text = agent_response.message
                st.markdown(response_text)

                # Check for editor modifications
                modified_content = None
                modification_reason = None

                if hasattr(agent_response, 'modified_content') and agent_response.modified_content:
                    modified_content = agent_response.modified_content
                    modification_reason = getattr(agent_response, 'modification_reason', 'Content updated')
            else:
                response_text = "AI agent unavailable. Please try again."
                st.warning(response_text)

        # Add to history
        session_data["chat_history"].append({
            "role": "assistant",
            "content": response_text,
            "timestamp": datetime.now().isoformat()
        })

        # Store pending approval in session state
        if modified_content:
            st.session_state.pending_approval = {
                "new_content": modified_content,
                "reason": modification_reason,
                "original_content": current_content
            }


def _get_tool_display_name(tool_name: str) -> str:
    """Get display name for tool."""
    tool_names = {
        "_validate_datacontract_tool": "Validating contract",
        "_search_odcs_documentation_tool": "Searching documentation",
        "_update_editor_content_tool": "Preparing editor update",
        "_load_template_tool": "Loading template",
        "_suggest_field_values_tool": "Suggesting values",
        "_analyze_section_tool": "Analyzing section",
    }
    return tool_names.get(tool_name, f"Using {tool_name}")


def _render_pending_changes_approval(
    session_data: Dict[str, Any],
    new_content: str,
    reason: str,
    original_content: str
) -> None:
    """
    Render prominent approval UI for pending editor changes.

    :param session_data: Session data dictionary
    :param new_content: Proposed new content
    :param reason: Reason for the change
    :param original_content: Original content before changes
    """
    # Prominent header with Santander branding
    st.markdown(
        """
        <div style="
            background: linear-gradient(90deg, #EC0000 0%, #C00000 100%);
            color: white;
            padding: 1rem 1.5rem;
            border-radius: 8px;
            margin: 1rem 0;
            font-weight: 600;
            font-size: 1.1rem;
            text-align: center;
            box-shadow: 0 4px 12px rgba(236, 0, 0, 0.3);
        ">
            📝 Editor Changes Ready for Review
        </div>
        """,
        unsafe_allow_html=True
    )

    # Show reason with emphasis
    st.info(f"**Changes**: {reason}")

    # Prominent action buttons at top
    col1, col2 = st.columns(2)

    with col1:
        if st.button(
            "✅ Accept Changes",
            type="primary",
            use_container_width=True,
            key="accept_changes_top"
        ):
            session_data["content"] = new_content
            session_data["has_unsaved_changes"] = True
            # Clear pending approval
            st.session_state.pending_approval = None
            st.success("Changes applied to editor!")
            st.rerun()

    with col2:
        if st.button(
            "❌ Reject Changes",
            use_container_width=True,
            key="reject_changes_top"
        ):
            # Clear pending approval
            st.session_state.pending_approval = None
            st.warning("Changes rejected. Editor unchanged.")
            st.rerun()

    # Show diff preview
    with st.expander("📋 Preview Changes", expanded=False):
        col1, col2 = st.columns(2)

        with col1:
            st.markdown("**Current Content**")
            preview_len = min(len(original_content), 500)
            st.code(
                original_content[:preview_len] + ("..." if len(original_content) > preview_len else ""),
                language="yaml"
            )

        with col2:
            st.markdown("**Proposed Content**")
            preview_len = min(len(new_content), 500)
            st.code(
                new_content[:preview_len] + ("..." if len(new_content) > preview_len else ""),
                language="yaml"
            )

