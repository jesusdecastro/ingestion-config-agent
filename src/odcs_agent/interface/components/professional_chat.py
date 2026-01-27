"""
Professional chat component with streaming support.

Provides a clean, modern chat interface with message history and streaming responses.
"""

import logging
from datetime import datetime
from typing import Any, Dict, List, Optional

import streamlit as st

logger = logging.getLogger(__name__)


def render_professional_chat(
    session_data: Dict[str, Any],
    agent: Any,
    agent_status: str
) -> None:
    """
    Render professional chat interface with streaming.

    :param session_data: Current session data
    :param agent: AI agent instance
    :param agent_status: Agent status (not_started, initializing, ready, failed)
    """
    # Chat header
    st.markdown("### AI Assistant")
    
    # Status indicator
    _render_status_indicator(agent_status)
    
    st.markdown("")  # Spacing
    
    # Chat history with scrollable container
    chat_history = session_data.get("chat_history", [])
    
    # Display messages
    chat_container = st.container()
    with chat_container:
        if not chat_history:
            _render_empty_state(agent_status)
        else:
            _render_message_history(chat_history)
    
    # Input area at bottom
    st.markdown("---")
    _render_chat_input(session_data, agent, agent_status)


def _render_status_indicator(agent_status: str) -> None:
    """Render agent status indicator."""
    if agent_status == "initializing":
        st.info("⏳ Connecting to AI...")
    elif agent_status == "ready":
        st.success("✅ AI Connected")
    elif agent_status == "failed":
        error_msg = st.session_state.get("agent_error", "")
        if "sso" in error_msg.lower() or "expired" in error_msg.lower():
            st.error("⚠️ AWS session expired")
            st.caption("Run: `aws sso login --profile tribu-aws`")
        else:
            st.error("⚠️ AI Connection Failed")
            with st.expander("Error Details"):
                st.code(error_msg)
        
        if st.button("Retry Connection", key="retry_agent"):
            st.session_state.agent_status = "not_started"
            st.rerun()
    else:
        st.info("⏳ Initializing AI...")


def _render_empty_state(agent_status: str) -> None:
    """Render empty chat state."""
    if agent_status == "ready":
        st.info("Ask questions about ODCS contracts, validation, or best practices.")
    elif agent_status == "initializing":
        st.info("AI is connecting... Please wait.")
    else:
        st.info("AI unavailable. Editor remains functional.")


def _render_message_history(chat_history: List[Dict[str, Any]]) -> None:
    """Render chat message history."""
    # Show last 20 messages
    for message in chat_history[-20:]:
        role = message.get("role", "user")
        content = message.get("content", "")
        timestamp = message.get("timestamp", "")
        
        if role == "user":
            _render_user_message(content, timestamp)
        else:
            _render_assistant_message(content, timestamp)


def _render_user_message(content: str, timestamp: str) -> None:
    """Render user message bubble."""
    st.markdown(
        f"""
        <div style="
            background-color: #f0f2f6;
            padding: 12px 16px;
            border-radius: 12px;
            margin: 8px 0;
            margin-left: 20%;
        ">
            <div style="font-size: 0.85em; color: #666; margin-bottom: 4px;">You</div>
            <div>{content}</div>
        </div>
        """,
        unsafe_allow_html=True
    )


def _render_assistant_message(content: str, timestamp: str) -> None:
    """Render assistant message bubble."""
    st.markdown(
        f"""
        <div style="
            background-color: #e8f4f8;
            padding: 12px 16px;
            border-radius: 12px;
            margin: 8px 0;
            margin-right: 20%;
        ">
            <div style="font-size: 0.85em; color: #666; margin-bottom: 4px;">AI Assistant</div>
            <div>{content}</div>
        </div>
        """,
        unsafe_allow_html=True
    )


def _render_chat_input(
    session_data: Dict[str, Any],
    agent: Any,
    agent_status: str
) -> None:
    """Render chat input area."""
    disabled = agent_status != "ready"
    
    with st.form(key="chat_form", clear_on_submit=True):
        user_input = st.text_area(
            "Message",
            height=100,
            placeholder="Ask about ODCS contracts..." if not disabled else "AI connecting...",
            disabled=disabled,
            label_visibility="collapsed"
        )
        
        col1, col2 = st.columns([1, 4])
        with col1:
            submitted = st.form_submit_button(
                "Send",
                type="primary",
                use_container_width=True,
                disabled=disabled
            )
        
        if submitted and user_input.strip():
            _handle_chat_message(user_input, session_data, agent)
            st.rerun()


def _handle_chat_message(
    message: str,
    session_data: Dict[str, Any],
    agent: Any
) -> None:
    """Handle chat message submission."""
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
                "format": session_data.get("format", "yaml")
            }
            
            # Call agent
            agent_response = agent.process_user_input(message, context)
            
            # Add response
            session_data["chat_history"].append({
                "role": "assistant",
                "content": agent_response.message,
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
