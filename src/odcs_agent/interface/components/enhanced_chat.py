"""
Enhanced chat component with professional UI following 2025 best practices.

Implements scrollable message window, proper message bubbles, typing indicators,
and modern chat UX patterns.
"""

import logging
from datetime import datetime
from typing import Any, Dict

import streamlit as st

logger = logging.getLogger(__name__)


def render_enhanced_chat(
    session_data: Dict[str, Any],
    agent: Any,
    agent_status: str
) -> None:
    """
    Render enhanced chat interface with fixed-height scrollable window.

    :param session_data: Current session data
    :param agent: AI agent instance
    :param agent_status: Agent status
    """
    # Chat header with status
    st.markdown("### AI Assistant")
    _render_status_badge(agent_status)
    
    # Fixed-height scrollable message area
    _render_message_area(session_data, agent_status)
    
    # Input area at bottom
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
    """Render scrollable message area with fixed height and proper scroll."""
    chat_history = session_data.get("chat_history", [])
    
    # Custom CSS for fixed-height scrollable chat window
    st.markdown(
        """
        <style>
        /* Fixed height chat container with scroll */
        .chat-window {
            height: 500px;
            overflow-y: auto;
            overflow-x: hidden;
            padding: 16px;
            background-color: #ffffff;
            border: 1px solid #e0e0e0;
            border-radius: 8px;
            margin-bottom: 16px;
        }
        
        /* Scrollbar styling */
        .chat-window::-webkit-scrollbar {
            width: 8px;
        }
        
        .chat-window::-webkit-scrollbar-track {
            background: #f1f1f1;
            border-radius: 4px;
        }
        
        .chat-window::-webkit-scrollbar-thumb {
            background: #888;
            border-radius: 4px;
        }
        
        .chat-window::-webkit-scrollbar-thumb:hover {
            background: #555;
        }
        
        /* Message styling */
        .chat-message {
            margin: 16px 0;
            display: flex;
            align-items: flex-start;
            animation: fadeIn 0.3s ease-in;
        }
        
        @keyframes fadeIn {
            from { opacity: 0; transform: translateY(10px); }
            to { opacity: 1; transform: translateY(0); }
        }
        
        .chat-message.user {
            justify-content: flex-end;
        }
        
        .chat-message.assistant {
            justify-content: flex-start;
        }
        
        .message-bubble {
            max-width: 75%;
            padding: 12px 16px;
            border-radius: 12px;
            word-wrap: break-word;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
            position: relative;
        }
        
        .message-bubble.user {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border-bottom-right-radius: 4px;
        }
        
        .message-bubble.assistant {
            background-color: #f8f9fa;
            color: #212529;
            border: 1px solid #e9ecef;
            border-bottom-left-radius: 4px;
        }
        
        .message-content {
            line-height: 1.6;
            font-size: 0.95rem;
        }
        
        .message-meta {
            font-size: 0.7rem;
            margin-top: 6px;
            opacity: 0.7;
        }
        
        .message-bubble.user .message-meta {
            color: rgba(255,255,255,0.9);
        }
        
        .message-bubble.assistant .message-meta {
            color: #6c757d;
        }
        
        /* Empty state */
        .empty-chat-state {
            height: 100%;
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            color: #6c757d;
            text-align: center;
            padding: 40px 20px;
        }
        
        .empty-chat-state h3 {
            color: #495057;
            margin-bottom: 12px;
            font-size: 1.2rem;
        }
        
        .empty-chat-state p {
            color: #6c757d;
            margin-bottom: 24px;
            font-size: 0.95rem;
        }
        </style>
        """,
        unsafe_allow_html=True
    )
    
    # Build messages HTML
    if not chat_history:
        messages_html = _build_empty_state_html(agent_status)
    else:
        messages_html = ""
        for message in chat_history[-50:]:
            messages_html += _build_message_html(message)
    
    # Render chat window with fixed height and scroll
    st.markdown(
        f'<div class="chat-window">{messages_html}</div>',
        unsafe_allow_html=True
    )
    
    # Auto-scroll to bottom using JavaScript
    st.markdown(
        """
        <script>
        const chatWindow = document.querySelector('.chat-window');
        if (chatWindow) {
            chatWindow.scrollTop = chatWindow.scrollHeight;
        }
        </script>
        """,
        unsafe_allow_html=True
    )


def _build_message_html(message: Dict[str, Any]) -> str:
    """Build HTML for individual message bubble."""
    role = message.get("role", "user")
    content = message.get("content", "")
    timestamp = message.get("timestamp", "")
    
    # Format timestamp
    try:
        dt = datetime.fromisoformat(timestamp)
        time_str = dt.strftime("%H:%M")
    except (ValueError, TypeError):
        time_str = ""
    
    # Convert markdown-style formatting to HTML (but don't escape HTML tags)
    # Only escape user-generated content that could be malicious
    import html
    
    # First escape any HTML to prevent XSS
    content_safe = html.escape(content)
    
    # Then convert markdown-style formatting back to HTML
    content_safe = content_safe.replace("\n", "<br>")
    # Convert **bold** to <strong>
    import re
    content_safe = re.sub(r'\*\*([^*]+)\*\*', r'<strong>\1</strong>', content_safe)
    # Convert bullet points
    content_safe = re.sub(r'•\s', r'<br>• ', content_safe)
    
    role_class = "user" if role == "user" else "assistant"
    role_label = "You" if role == "user" else "Assistant"
    
    return f"""
        <div class="chat-message {role_class}">
            <div class="message-bubble {role_class}">
                <div class="message-content">{content_safe}</div>
                <div class="message-meta">{role_label} • {time_str}</div>
            </div>
        </div>
    """


def _build_empty_state_html(agent_status: str) -> str:
    """Build HTML for empty chat state."""
    if agent_status == "ready":
        return """
            <div class="empty-chat-state">
                <h3>Welcome to ODCS Assistant</h3>
                <p>Ask me anything about ODCS DataContracts.<br>
                I can help you create, validate, and improve your contracts.</p>
            </div>
        """
    elif agent_status == "initializing":
        return """
            <div class="empty-chat-state">
                <h3>Connecting to AI Assistant</h3>
                <p>Please wait a moment...</p>
            </div>
        """
    else:
        return """
            <div class="empty-chat-state">
                <h3>AI Assistant Unavailable</h3>
                <p>The editor remains functional for manual editing.</p>
            </div>
        """


def _render_input_area(
    session_data: Dict[str, Any],
    agent: Any,
    agent_status: str
) -> None:
    """Render input area with send button."""
    disabled = agent_status != "ready"
    
    with st.form(key="chat_form_enhanced", clear_on_submit=True):
        user_input = st.text_area(
            "Message",
            height=80,
            placeholder=(
                "Type your message..." if not disabled
                else "Connecting to AI..."
            ),
            disabled=disabled,
            label_visibility="collapsed"
        )
        
        col1, col2 = st.columns([4, 1])
        with col2:
            submitted = st.form_submit_button(
                "Send",
                type="primary",
                use_container_width=True,
                disabled=disabled
            )
        with col1:
            if st.form_submit_button(
                "Clear History",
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
