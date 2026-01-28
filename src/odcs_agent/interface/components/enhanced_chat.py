"""
Enhanced chat component with professional UI following 2025 best practices.

Implements scrollable message window, proper message bubbles, typing indicators,
and modern chat UX patterns.
"""

import asyncio
import html
import logging
import re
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
    
    # Sanitize content - allow safe HTML tags but escape dangerous ones
    content_safe = _sanitize_html_content(content)
    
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


def _sanitize_html_content(content: str) -> str:
    """Sanitize HTML content - allow safe tags, escape dangerous ones."""
    # List of safe HTML tags we want to allow
    safe_tags = ['br', 'strong', 'em', 'b', 'i', 'u', 'p', 'ul', 'ol', 'li', 'code', 'pre']
    
    # First, escape script and style tags completely
    content = re.sub(r'<script[^>]*>.*?</script>', '', content, flags=re.IGNORECASE | re.DOTALL)
    content = re.sub(r'<style[^>]*>.*?</style>', '', content, flags=re.IGNORECASE | re.DOTALL)
    
    # Convert markdown-style formatting to HTML
    content = content.replace("\n", "<br>")
    content = re.sub(r'\*\*([^*]+)\*\*', r'<strong>\1</strong>', content)
    content = re.sub(r'\*([^*]+)\*', r'<em>\1</em>', content)
    
    # Escape any remaining < and > that aren't part of safe tags
    # This is a simple approach - for production, use a proper HTML sanitizer library
    def escape_unsafe_tags(match):
        tag = match.group(1).lower()
        if tag.startswith('/'):
            tag_name = tag[1:]
        else:
            tag_name = tag.split()[0] if ' ' in tag else tag
        
        if tag_name in safe_tags:
            return match.group(0)  # Keep safe tags
        else:
            return html.escape(match.group(0))  # Escape unsafe tags
    
    # This regex matches HTML tags
    content = re.sub(r'<([^>]+)>', escape_unsafe_tags, content)
    
    return content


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
    """Render input area with send button and advanced features."""
    disabled = agent_status != "ready"
    
    # Show regenerate button if there's a last message
    chat_history = session_data.get("chat_history", [])
    if len(chat_history) >= 2 and chat_history[-1]["role"] == "assistant":
        col1, col2 = st.columns([4, 1])
        with col2:
            if st.button("🔄 Regenerate", use_container_width=True, disabled=disabled):
                # Remove last assistant message and regenerate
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
    
    # Check for regeneration request
    regenerate_msg = st.session_state.pop("regenerate_message", None)
    
    with st.form(key="chat_form_enhanced", clear_on_submit=True):
        user_input = st.text_area(
            "Message",
            height=80,
            placeholder=(
                "Type your message..." if not disabled
                else "Connecting to AI..."
            ),
            disabled=disabled,
            label_visibility="collapsed",
            value=regenerate_msg or ""
        )
        
        col1, col2, col3 = st.columns([3, 1, 1])
        with col1:
            submitted = st.form_submit_button(
                "Send",
                type="primary",
                use_container_width=True,
                disabled=disabled
            )
        with col2:
            if st.form_submit_button(
                "Clear History",
                use_container_width=True,
                disabled=disabled
            ):
                session_data["chat_history"] = []
                st.rerun()
        with col3:
            # Settings button (placeholder for future)
            if st.form_submit_button(
                "⚙️",
                use_container_width=True,
                disabled=disabled,
                help="Chat settings"
            ):
                st.session_state.show_chat_settings = True
        
        if submitted and user_input.strip():
            _handle_chat_message(user_input, session_data, agent)
            st.rerun()
    
    # Show chat settings if requested
    if st.session_state.get("show_chat_settings"):
        with st.expander("⚙️ Chat Settings", expanded=True):
            st.markdown("### Chat Preferences")
            
            # Language preference
            language_pref = st.selectbox(
                "Preferred Language",
                options=["Auto-detect", "English", "Español", "Français"],
                index=0,
                help="Choose your preferred language for AI responses"
            )
            
            # Thought process visibility
            show_thoughts = st.checkbox(
                "Show thinking process",
                value=True,
                help="Display what the AI is doing while processing your request"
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
                if st.button("Save Settings", type="primary", use_container_width=True):
                    # Save to session state
                    st.session_state.chat_language = language_pref
                    st.session_state.chat_show_thoughts = show_thoughts
                    st.session_state.chat_response_style = response_style
                    st.session_state.show_chat_settings = False
                    st.success("Settings saved!")
                    st.rerun()
            
            with col2:
                if st.button("Cancel", use_container_width=True):
                    st.session_state.show_chat_settings = False
                    st.rerun()


def _handle_chat_message(
    message: str,
    session_data: Dict[str, Any],
    agent: Any
) -> None:
    """Handle chat message submission with streaming support."""
    if "chat_history" not in session_data:
        session_data["chat_history"] = []
    
    # Add user message
    session_data["chat_history"].append({
        "role": "user",
        "content": message,
        "timestamp": datetime.now().isoformat()
    })
    
    # Create placeholder for streaming response
    response_placeholder = st.empty()
    thought_placeholder = st.empty()
    
    # Stream AI response
    try:
        if agent and hasattr(agent, 'process_user_input_stream'):
            import asyncio
            
            # Get or create event loop
            try:
                loop = asyncio.get_event_loop()
            except RuntimeError:
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
            
            # Run streaming
            loop.run_until_complete(
                _stream_agent_response(
                    agent, message, session_data, 
                    response_placeholder, thought_placeholder
                )
            )
        else:
            # Fallback to non-streaming
            _handle_chat_message_fallback(
                message, session_data, agent, response_placeholder
            )
    
    except Exception as e:
        logger.error("Chat error: %s", e)
        session_data["chat_history"].append({
            "role": "assistant",
            "content": f"Error: {str(e)}",
            "timestamp": datetime.now().isoformat()
        })


async def _stream_agent_response(
    agent: Any,
    message: str,
    session_data: Dict[str, Any],
    response_placeholder: Any,
    thought_placeholder: Any
) -> None:
    """Stream agent response with enhanced thought process visualization."""
    current_content = session_data.get("content", "")
    context = {
        "datacontract": current_content,
        "current_section": session_data.get("current_section"),
        "format": session_data.get("format", "yaml"),
        "session_id": session_data.get("id")
    }
    
    full_response = ""
    thoughts = []
    current_tool = None
    modified_content = None
    modification_reason = None
    show_thoughts = True
    
    try:
        async for event in agent.process_user_input_stream(message, context):
            # Handle tool usage start (thought process)
            if "current_tool_use" in event and event["current_tool_use"].get("name"):
                tool_name = event["current_tool_use"].get("name")
                
                # Mark previous tool as complete
                if current_tool and thoughts:
                    thoughts[-1] = thoughts[-1].replace("⏳", "✓").replace("🔄", "✓")
                
                # Add new tool
                tool_display = {
                    "_validate_datacontract_tool": "🔍 Validating contract",
                    "_search_odcs_documentation_tool": "📚 Searching documentation",
                    "_update_editor_content_tool": "✏️ Updating editor",
                    "_load_template_tool": "📋 Loading template",
                    "_suggest_field_values_tool": "💡 Suggesting values",
                    "_analyze_section_tool": "📊 Analyzing section",
                }.get(tool_name, f"🔧 Using {tool_name}")
                
                thoughts.append(f"⏳ {tool_display}...")
                current_tool = tool_name
                
                # Show thoughts in collapsible section
                if show_thoughts:
                    thought_html = _build_thought_process_html(thoughts, expanded=True)
                    thought_placeholder.markdown(thought_html, unsafe_allow_html=True)
            
            # Handle text streaming
            if "data" in event:
                full_response += event["data"]
                # Show response with cursor
                response_placeholder.markdown(full_response + "▌")
            
            # Handle completion
            if event.get("type") == "complete":
                # Mark last tool as complete
                if thoughts:
                    thoughts[-1] = thoughts[-1].replace("⏳", "✓").replace("🔄", "✓")
                    thought_html = _build_thought_process_html(thoughts, expanded=False)
                    thought_placeholder.markdown(thought_html, unsafe_allow_html=True)
                
                # Get modified content if available
                if event.get("modified_content"):
                    modified_content = event["modified_content"]
                    modification_reason = event.get("modification_reason")
            
            # Handle errors
            if event.get("type") == "error":
                full_response = event.get("message", "An error occurred")
                if thoughts:
                    thoughts.append("❌ Error occurred")
                    thought_html = _build_thought_process_html(thoughts, expanded=True)
                    thought_placeholder.markdown(thought_html, unsafe_allow_html=True)
                break
        
        # Remove cursor from final response
        response_placeholder.markdown(full_response)
        
        # Collapse thoughts after 3 seconds
        if thoughts:
            await asyncio.sleep(3)
            thought_html = _build_thought_process_html(thoughts, expanded=False)
            thought_placeholder.markdown(thought_html, unsafe_allow_html=True)
        
        # Update editor if content was modified
        if modified_content:
            session_data["content"] = modified_content
            session_data["has_unsaved_changes"] = True
            full_response += f"\n\n✏️ I've updated the editor content: {modification_reason}"
        
        # Add assistant response to history
        session_data["chat_history"].append({
            "role": "assistant",
            "content": full_response,
            "timestamp": datetime.now().isoformat()
        })
    
    except Exception as e:
        logger.error("Streaming error: %s", e)
        response_placeholder.error(f"Error during streaming: {str(e)}")
        session_data["chat_history"].append({
            "role": "assistant",
            "content": f"Error: {str(e)}",
            "timestamp": datetime.now().isoformat()
        })


def _build_thought_process_html(thoughts: list[str], expanded: bool = True) -> str:
    """Build HTML for thought process visualization with collapsible design."""
    if not thoughts:
        return ""
    
    # Count completed vs in-progress
    completed = sum(1 for t in thoughts if "✓" in t)
    total = len(thoughts)
    in_progress = any("⏳" in t or "🔄" in t for t in thoughts)
    
    # Determine border color
    if in_progress:
        border_color = "#667eea"  # Purple for in-progress
        bg_color = "#f8f9fa"
    elif completed == total:
        border_color = "#28a745"  # Green for complete
        bg_color = "#f0f8f4"
    else:
        border_color = "#dc3545"  # Red for errors
        bg_color = "#fef5f5"
    
    # Build thoughts list
    thoughts_html = "<br>".join(thoughts)
    
    # Collapsible design
    toggle_text = "▼ Thinking process" if expanded else "▶ Thinking process"
    
    return f"""
    <div style="margin-bottom: 12px;">
        <details {"open" if expanded else ""}>
            <summary style="
                cursor: pointer;
                padding: 8px 12px;
                background-color: {bg_color};
                border-left: 3px solid {border_color};
                border-radius: 4px;
                font-size: 0.85rem;
                font-weight: 500;
                color: #495057;
                user-select: none;
            ">
                {toggle_text} ({completed}/{total} steps)
            </summary>
            <div style="
                padding: 12px;
                background-color: {bg_color};
                border-left: 3px solid {border_color};
                border-radius: 0 0 4px 4px;
                font-size: 0.85rem;
                color: #666;
                margin-top: -4px;
            ">
                {thoughts_html}
            </div>
        </details>
    </div>
    """


def _handle_chat_message_fallback(
    message: str,
    session_data: Dict[str, Any],
    agent: Any,
    response_placeholder: Any
) -> None:
    """Fallback to non-streaming chat handling."""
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
            if hasattr(agent_response, 'modified_content') and agent_response.modified_content:
                session_data["content"] = agent_response.modified_content
                session_data["has_unsaved_changes"] = True
                response_text = (
                    f"{agent_response.message}\n\n"
                    "✏️ I've updated the editor content."
                )
            else:
                response_text = agent_response.message
            
            # Show response
            response_placeholder.markdown(response_text)
            
            # Add response
            session_data["chat_history"].append({
                "role": "assistant",
                "content": response_text,
                "timestamp": datetime.now().isoformat()
            })
        else:
            response_text = "AI agent unavailable. Please try again."
            response_placeholder.markdown(response_text)
            session_data["chat_history"].append({
                "role": "assistant",
                "content": response_text,
                "timestamp": datetime.now().isoformat()
            })
    
    except Exception as e:
        logger.error("Chat error: %s", e)
        response_placeholder.error(f"Error: {str(e)}")
        session_data["chat_history"].append({
            "role": "assistant",
            "content": f"Error: {str(e)}",
            "timestamp": datetime.now().isoformat()
        })
