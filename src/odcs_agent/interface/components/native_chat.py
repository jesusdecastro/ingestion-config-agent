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

    # VERY PROMINENT chat header with Santander branding
    st.markdown(
        """
        <div style="
            background: linear-gradient(90deg, #EC0000 0%, #C00000 100%);
            color: white;
            padding: 1rem 1.5rem;
            border-radius: 8px;
            margin-bottom: 1rem;
            font-weight: 700;
            font-size: 1.3rem;
            text-align: center;
            box-shadow: 0 4px 12px rgba(236, 0, 0, 0.3);
        ">
            💬 AI ASSISTANT CHAT
        </div>
        """,
        unsafe_allow_html=True
    )
    
    # Status indicator
    _render_status_indicator(agent_status)

    # Chat messages container with VERY visible height
    st.markdown("---")
    st.markdown("**Messages:**")
    
    chat_container = st.container(height=500)

    with chat_container:
        # Render all messages using native st.chat_message
        for message in session_data["chat_history"]:
            _render_chat_message(message)

        # Show empty state if no messages
        if not session_data["chat_history"]:
            _render_empty_state(agent_status)

    # Chat input at bottom - VERY VISIBLE
    st.markdown("---")
    st.markdown("**Type your message:**")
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
    """Render prominent empty state when no messages exist."""
    if agent_status == "ready":
        st.markdown(
            """
            <div style="
                text-align: center;
                padding: 3rem 1.5rem;
                background: linear-gradient(135deg, #f8f9fa 0%, #e9ecef 100%);
                border-radius: 8px;
                border: 2px dashed #EC0000;
                margin: 2rem 0;
            ">
                <div style="font-size: 3rem; margin-bottom: 1rem;">💬</div>
                <div style="font-size: 1.2rem; font-weight: 600; color: #EC0000; margin-bottom: 0.5rem;">
                    Start a Conversation
                </div>
                <div style="color: #666; font-size: 0.95rem; line-height: 1.6;">
                    Ask me anything about ODCS DataContracts.<br>
                    I can help you create, validate, and improve your contracts.
                </div>
                <div style="margin-top: 1.5rem; padding: 1rem; background: white; border-radius: 6px; text-align: left;">
                    <div style="font-weight: 600; margin-bottom: 0.5rem; color: #333;">Try asking:</div>
                    <div style="color: #666; font-size: 0.85rem; line-height: 1.8;">
                        • "Add a description field to metadata"<br>
                        • "Validate my current contract"<br>
                        • "What fields are required in the info section?"<br>
                        • "Show me an example of a data quality rule"
                    </div>
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )
    elif agent_status == "initializing":
        st.info("Connecting to AI Assistant...", icon="⏳")
    else:
        st.warning(
            "AI Assistant unavailable. The editor remains functional for manual editing.",
            icon="⚠️"
        )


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

    # Get agent response
    try:
        if agent and hasattr(agent, 'process_user_input_stream'):
            # Use streaming if available
            _handle_streaming_response(message, session_data, agent)
        else:
            # Fallback to non-streaming
            _handle_non_streaming_response(message, session_data, agent)
    except Exception as e:
        logger.error("Error processing message: %s", e)
        session_data["chat_history"].append({
            "role": "assistant",
            "content": f"Error: {str(e)}",
            "timestamp": datetime.now().isoformat()
        })

    st.rerun()


def _handle_streaming_response(
    message: str,
    session_data: Dict[str, Any],
    agent: Any
) -> None:
    """Handle streaming agent response."""
    # Prepare context with parsed content
    current_content = session_data.get("content", "")
    content_format = session_data.get("format", "yaml")
    
    # Parse YAML/JSON content for agent context
    parsed_content = _parse_editor_content(current_content, content_format)
    
    context = {
        "datacontract": parsed_content,  # Parsed dict for agent
        "datacontract_raw": current_content,  # Raw string for reference
        "current_section": session_data.get("current_section"),
        "format": content_format,
        "session_id": session_data.get("id")
    }

    # Create placeholders for streaming
    with st.chat_message("assistant", avatar="🤖"):
        response_placeholder = st.empty()
        thinking_placeholder = st.empty()

        # Stream response
        full_response = ""
        thoughts = []
        modified_content = None
        modification_reason = None
        current_tool = None  # Track current tool to avoid duplicates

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
                        
                        # Only add if it's a different tool than the current one
                        if tool_name != current_tool:
                            current_tool = tool_name
                            tool_display = _get_tool_display_name(tool_name)
                            
                            # Mark previous tool as complete if exists
                            if thoughts and thoughts[-1].startswith("⏳"):
                                thoughts[-1] = thoughts[-1].replace("⏳", "✓")
                            
                            # Add new tool
                            thoughts.append(f"⏳ {tool_display}...")

                            # Show thinking process
                            if st.session_state.get("chat_show_thinking", True):
                                thinking_placeholder.info("\n".join(thoughts))

                    # Handle text streaming
                    if "data" in event:
                        full_response += event["data"]
                        response_placeholder.markdown(full_response + "▌")

                    # Handle completion
                    if event.get("type") == "complete":
                        # Mark last tool as complete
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

        # Handle pending changes
        if modified_content:
            _render_pending_changes_approval(
                session_data,
                modified_content,
                modification_reason,
                current_content
            )


def _handle_non_streaming_response(
    message: str,
    session_data: Dict[str, Any],
    agent: Any
) -> None:
    """Handle non-streaming agent response."""
    # Prepare context with parsed content
    current_content = session_data.get("content", "")
    content_format = session_data.get("format", "yaml")
    
    # Parse YAML/JSON content for agent context
    parsed_content = _parse_editor_content(current_content, content_format)
    
    context = {
        "datacontract": parsed_content,  # Parsed dict for agent
        "datacontract_raw": current_content,  # Raw string for reference
        "current_section": session_data.get("current_section"),
        "format": content_format,
        "session_id": session_data.get("id")
    }

    # Show thinking indicator
    with st.chat_message("assistant", avatar="🤖"):
        with st.spinner("Processing..."):
            if agent:
                agent_response = agent.process_user_input(message, context)

                # Display response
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

        # Handle pending changes
        if modified_content:
            _render_pending_changes_approval(
                session_data,
                modified_content,
                modification_reason,
                current_content
            )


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
    Render approval UI for pending editor changes.

    :param session_data: Session data dictionary
    :param new_content: Proposed new content
    :param reason: Reason for the change
    :param original_content: Original content before changes
    """
    st.markdown("---")
    st.markdown("### Pending Changes")

    # Show reason
    st.info(f"**Reason**: {reason}")

    # Show diff preview
    with st.expander("Preview Changes", expanded=True):
        col1, col2 = st.columns(2)

        with col1:
            st.markdown("**Current Content**")
            st.code(original_content[:500] + ("..." if len(original_content) > 500 else ""), language="yaml")

        with col2:
            st.markdown("**Proposed Content**")
            st.code(new_content[:500] + ("..." if len(new_content) > 500 else ""), language="yaml")

    # Approval buttons
    col1, col2, col3 = st.columns([1, 1, 2])

    with col1:
        if st.button("✅ Accept Changes", type="primary", use_container_width=True, key="accept_changes"):
            session_data["content"] = new_content
            session_data["has_unsaved_changes"] = True
            st.success("Changes applied to editor")
            st.rerun()

    with col2:
        if st.button("❌ Reject Changes", use_container_width=True, key="reject_changes"):
            st.warning("Changes rejected. Editor content unchanged.")
            st.rerun()

    with col3:
        st.caption("Review the proposed changes before accepting")

