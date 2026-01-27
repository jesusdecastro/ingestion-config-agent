"""
Enhanced chat component with professional UI following 2025 best practices.

Implements scrollable message window, proper message bubbles, typing indicators,
and modern chat UX patterns.
"""

import logging
from datetime import datetime
from typing import Any, Dict, List, Optional

import streamlit as st

logger = logging.getLogger(__name__)


def render_enhanced_chat(
    session_data: Dict[str, Any],
    agent: Any,
    agent_status: str
) -> None:
    """
    Render enhanced chat interface with modern UX patterns.

    :param session_data: Current session data
    :param agent: AI agent instance
    :param agent_status: Agent status
    """
    # Chat header with status
    st.markdown("### AI Assistant")
    _render_status_badge(agent_status)
    
    # Scrollable message container
    chat_container = st.container()
    with chat_container:
        _render_message_area(session_data, agent_status)
    
    # Input area at bottom
    st.markdown("---")
    _render_input_area(session_data, agent, agent_status)


def _render_status_badge(agent_status: str) -> None:
    """Render compact status badge."""
    status_config = {
        "ready": ("✅", "Connected", "#28a745"),
        "initializing": ("⏳", "Connecting...", "#ffc107"),
        "failed": ("❌", "Disconnected", "#dc3545"),
        "not_started": ("⏳", "Starting...", "#6c757d")
    }
    
    icon, text, color = status_config.get(
        agent_status, ("⏳", "Unknown", "#6c757d")
    )
    
    st.markdown(
        f"""
        <div style="
            display: inline-block;
            padding: 4px 12px;
            background-color: {color}15;
            border-left: 3px solid {color};
            border-radius: 4px;
            margin-bottom: 1rem;
        ">
            <span style="color: {color}; font-weight: 500;">
                {icon} {text}
            </span>
        </div>
        """,
        unsafe_allow_html=True
    )
    
    # Show retry button for failed status
    if agent_status == "failed":
        error_msg = st.session_state.get("agent_error", "")
        with st.expander("Error Details"):
            st.code(error_msg)
        if st.button("Retry Connection", key="retry_agent_enhanced"):
            st.session_state.agent_status = "not_started"
            st.rerun()


def _render_message_area(
    session_data: Dict[str, Any],
    agent_status: str
) -> None:
    """Render scrollable message area with proper bubbles."""
    chat_history = session_data.get("chat_history", [])
    
    if not chat_history:
        _render_empty_state(agent_status)
        return
    
    # Custom CSS for message bubbles
    st.markdown(
        """
        <style>
        .chat-message {
            margin: 12px 0;
            display: flex;
            align-items: flex-start;
        }
        .chat-message.user {
            justify-content: flex-end;
        }
        .chat-message.assistant {
            justify-content: flex-start;
        }
        .message-bubble {
            max-width: 70%;
            padding: 12px 16px;
            border-radius: 12px;
            word-wrap: break-word;
            box-shadow: 0 1px 2px rgba(0,0,0,0.1);
        }
        .message-bubble.user {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border-bottom-right-radius: 4px;
        }
        .message-bubble.assistant {
            background-color: #f0f2f6;
            color: #1f1f1f;
            border-bottom-left-radius: 4px;
        }
        .message-meta {
            font-size: 0.75rem;
            color: #666;
            margin-top: 4px;
            opacity: 0.8;
        }
        .message-content {
            line-height: 1.5;
        }
        </style>
        """,
        unsafe_allow_html=True
    )
    
    # Render messages (last 50 for performance)
    for message in chat_history[-50:]:
        _render_message_bubble(message)


def _render_message_bubble(message: Dict[str, Any]) -> None:
    """Render individual message bubble with proper styling."""
    role = message.get("role", "user")
    content = message.get("content", "")
    timestamp = message.get("timestamp", "")
    
    # Format timestamp
    try:
        dt = datetime.fromisoformat(timestamp)
        time_str = dt.strftime("%H:%M")
    except (ValueError, TypeError):
        time_str = ""
    
    # Escape HTML in content
    content_escaped = (
        content.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace("\n", "<br>")
    )
    
    role_class = "user" if role == "user" else "assistant"
    role_label = "You" if role == "user" else "AI Assistant"
    
    st.markdown(
        f"""
        <div class="chat-message {role_class}">
            <div class="message-bubble {role_class}">
                <div class="message-content">{content_escaped}</div>
                <div class="message-meta">{role_label} • {time_str}</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )


def _render_empty_state(agent_status: str) -> None:
    """Render empty chat state with helpful message."""
    if agent_status == "ready":
        st.info(
            "👋 Welcome! Ask me anything about ODCS DataContracts. "
            "I can help you create, validate, and improve your contracts."
        )
        
        # Quick action suggestions
        st.markdown("**Quick actions:**")
        col1, col2 = st.columns(2)
        with col1:
            if st.button("📋 Explain ODCS", key="quick_explain"):
                st.session_state.quick_message = "What is ODCS?"
                st.rerun()
        with col2:
            if st.button("✨ Create contract", key="quick_create"):
                st.session_state.quick_message = (
                    "Help me create a new DataContract"
                )
                st.rerun()
    elif agent_status == "initializing":
        st.info("⏳ AI is connecting... Please wait a moment.")
    else:
        st.info(
            "ℹ️ AI is currently unavailable. "
            "The editor remains functional for manual editing."
        )


def _render_input_area(
    session_data: Dict[str, Any],
    agent: Any,
    agent_status: str
) -> None:
    """Render input area with send button."""
    disabled = agent_status != "ready"
    
    # Check for quick message
    quick_msg = st.session_state.pop("quick_message", None)
    
    with st.form(key="chat_form_enhanced", clear_on_submit=True):
        user_input = st.text_area(
            "Message",
            height=100,
            placeholder=(
                "Ask about ODCS contracts..." if not disabled
                else "AI connecting..."
            ),
            disabled=disabled,
            label_visibility="collapsed",
            value=quick_msg or ""
        )
        
        col1, col2, col3 = st.columns([1, 1, 3])
        with col1:
            submitted = st.form_submit_button(
                "Send",
                type="primary",
                use_container_width=True,
                disabled=disabled
            )
        with col2:
            if st.form_submit_button(
                "Clear",
                use_container_width=True,
                disabled=disabled
            ):
                session_data["chat_history"] = []
                st.rerun()
        
        if submitted and user_input.strip():
            _handle_chat_message(user_input, session_data, agent)
            st.rerun()


def _handle_chat_message(
    message: str,
    session_data: Dict[str, Any],
    agent: Any
) -> None:
    """Handle chat message submission with editor modification support."""
    if "chat_history" not in session_data:
        session_data["chat_history"] = []
    
    # Add user message
    session_data["chat_history"].append({
        "role": "user",
        "content": message,
        "timestamp": datetime.now().isoformat()
    })
    
    # Get AI response
    try:
        if agent:
            current_content = session_data.get("content", "")
            context = {
                "datacontract": current_content,
                "current_section": session_data.get("current_section"),
                "format": session_data.get("format", "yaml"),
                "session_id": session_data.get("id")
            }
            
            # Call agent
            agent_response = agent.process_user_input(message, context)
            
            # Check if agent modified the content
            if hasattr(agent_response, 'modified_content'):
                session_data["content"] = agent_response.modified_content
                session_data["has_unsaved_changes"] = True
                response_text = (
                    f"{agent_response.message}\n\n"
                    "✏️ I've updated the editor content."
                )
            else:
                response_text = agent_response.message
            
            # Add response
            session_data["chat_history"].append({
                "role": "assistant",
                "content": response_text,
                "timestamp": datetime.now().isoformat()
            })
        else:
            session_data["chat_history"].append({
                "role": "assistant",
                "content": "AI agent unavailable. Please try again.",
                "timestamp": datetime.now().isoformat()
            })
    
    except Exception as e:
        logger.error("Chat error: %s", e)
        session_data["chat_history"].append({
            "role": "assistant",
            "content": f"Error: {str(e)}",
            "timestamp": datetime.now().isoformat()
        })
