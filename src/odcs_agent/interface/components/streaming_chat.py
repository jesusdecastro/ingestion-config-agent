"""Streaming chat component with real-time AI responses."""

import streamlit as st
import time
from typing import Dict, Any, List, Optional, Generator
import logging

logger = logging.getLogger(__name__)


class StreamingChatComponent:
    """Streaming chat interface with context-aware AI assistance."""
    
    def __init__(self, agent):
        """Initialize streaming chat component.
        
        :param agent: ODCS Agent instance
        """
        self.agent = agent
        self.batch_delay = 0.05  # 50ms batching for smooth animation
    
    def render_chat_interface(
        self,
        context: Optional[Dict[str, Any]] = None
    ) -> None:
        """Render streaming chat interface.
        
        :param context: Current application context
        """
        st.markdown("### AI Assistant")
        
        # Initialize chat history
        if "chat_history" not in st.session_state:
            st.session_state.chat_history = []
        
        if "streaming_response" not in st.session_state:
            st.session_state.streaming_response = ""
        
        # Chat history container
        chat_container = st.container()
        
        with chat_container:
            self._render_chat_history()
        
        # Context panel (collapsible)
        with st.expander("📋 Current Context", expanded=False):
            self._render_context_panel(context)
        
        st.divider()
        
        # Chat input
        self._render_chat_input(context)
        
        # Suggested prompts
        self._render_suggested_prompts(context)
    
    def _render_chat_history(self) -> None:
        """Render chat message history."""
        for message in st.session_state.chat_history:
            role = message["role"]
            content = message["content"]
            
            if role == "user":
                st.markdown(
                    f"<div style='background: #e3f2fd; padding: 12px; "
                    f"border-radius: 8px; margin: 8px 0;'>"
                    f"<strong>You:</strong><br>{content}</div>",
                    unsafe_allow_html=True
                )
            else:
                st.markdown(
                    f"<div style='background: #f5f5f5; padding: 12px; "
                    f"border-radius: 8px; margin: 8px 0;'>"
                    f"<strong>AI:</strong><br>{content}</div>",
                    unsafe_allow_html=True
                )
    
    def _render_context_panel(
        self, 
        context: Optional[Dict[str, Any]]
    ) -> None:
        """Render current context information."""
        if not context:
            st.info("No context available")
            return
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.metric(
                "Current Section",
                context.get("current_section", "None")
            )
        
        with col2:
            completed = len(context.get("completed_sections", []))
            st.metric("Progress", f"{completed}/5")
        
        if context.get("validation_errors"):
            st.warning(
                f"⚠️ {len(context['validation_errors'])} validation errors"
            )
    
    def _render_chat_input(
        self, 
        context: Optional[Dict[str, Any]]
    ) -> None:
        """Render chat input with streaming response."""
        user_input = st.chat_input(
            "Ask me anything about ODCS DataContracts...",
            key="chat_input"
        )
        
        if user_input:
            # Add user message to history
            st.session_state.chat_history.append({
                "role": "user",
                "content": user_input
            })
            
            # Generate contextual prompt
            contextual_prompt = self._build_contextual_prompt(
                user_input, 
                context
            )
            
            # Stream response
            response = self._stream_agent_response(contextual_prompt)
            
            # Add AI response to history
            st.session_state.chat_history.append({
                "role": "assistant",
                "content": response
            })
            
            st.rerun()
    
    def _render_suggested_prompts(
        self, 
        context: Optional[Dict[str, Any]]
    ) -> None:
        """Render contextual suggested prompts."""
        suggestions = self._get_contextual_suggestions(context)
        
        if suggestions:
            st.markdown("**Suggestions:**")
            
            for i, suggestion in enumerate(suggestions[:3], 1):
                if st.button(
                    suggestion, 
                    key=f"suggestion_{i}",
                    use_container_width=True
                ):
                    # Trigger chat with suggestion
                    st.session_state.chat_history.append({
                        "role": "user",
                        "content": suggestion
                    })
                    
                    contextual_prompt = self._build_contextual_prompt(
                        suggestion, 
                        context
                    )
                    
                    response = self._stream_agent_response(contextual_prompt)
                    
                    st.session_state.chat_history.append({
                        "role": "assistant",
                        "content": response
                    })
                    
                    st.rerun()
    
    def _build_contextual_prompt(
        self,
        user_message: str,
        context: Optional[Dict[str, Any]]
    ) -> str:
        """Build context-aware prompt for agent.
        
        :param user_message: User's message
        :param context: Application context
        :returns: Contextual prompt
        """
        if not context:
            return user_message
        
        context_str = f"""
Current Context:
- Section: {context.get('current_section', 'None')}
- Completed: {len(context.get('completed_sections', []))}/5 sections
- Experience Level: {context.get('experience_level', 'Unknown')}
- Validation Errors: {len(context.get('validation_errors', []))}

User Question: {user_message}

Provide helpful, contextual assistance for creating ODCS DataContracts.
"""
        return context_str
    
    def _stream_agent_response(self, prompt: str) -> str:
        """Stream agent response with real-time display.
        
        :param prompt: Prompt for agent
        :returns: Complete response
        """
        response_placeholder = st.empty()
        accumulated_text = ""
        
        try:
            # Show typing indicator
            with st.spinner("AI is thinking..."):
                time.sleep(0.5)  # Brief delay for UX
            
            # Check if agent supports streaming
            if hasattr(self.agent, 'stream_response'):
                # Stream tokens
                for token in self.agent.stream_response(prompt):
                    accumulated_text += token
                    response_placeholder.markdown(
                        f"<div style='background: #f5f5f5; padding: 12px; "
                        f"border-radius: 8px;'>{accumulated_text}</div>",
                        unsafe_allow_html=True
                    )
                    time.sleep(self.batch_delay)
            else:
                # Fallback to non-streaming
                accumulated_text = self._get_agent_response(prompt)
                response_placeholder.markdown(
                    f"<div style='background: #f5f5f5; padding: 12px; "
                    f"border-radius: 8px;'>{accumulated_text}</div>",
                    unsafe_allow_html=True
                )
        
        except Exception as e:
            logger.error(f"Error streaming response: {e}")
            accumulated_text = (
                "I apologize, but I encountered an error. "
                "Please try again or rephrase your question."
            )
            response_placeholder.error(accumulated_text)
        
        return accumulated_text
    
    def _get_agent_response(self, prompt: str) -> str:
        """Get non-streaming agent response.
        
        :param prompt: Prompt for agent
        :returns: Response text
        """
        try:
            # Use agent's chat method
            if hasattr(self.agent, 'chat'):
                response = self.agent.chat(prompt)
                return response.get("content", "No response generated")
            
            # Fallback to basic response
            return (
                "I'm here to help with ODCS DataContracts. "
                "What would you like to know?"
            )
        
        except Exception as e:
            logger.error(f"Error getting agent response: {e}")
            return "I encountered an error. Please try again."
    
    def _get_contextual_suggestions(
        self, 
        context: Optional[Dict[str, Any]]
    ) -> List[str]:
        """Get contextual prompt suggestions.
        
        :param context: Application context
        :returns: List of suggested prompts
        """
        if not context:
            return [
                "What is an ODCS DataContract?",
                "Help me get started",
                "Show me an example"
            ]
        
        current_section = context.get("current_section")
        completed = context.get("completed_sections", [])
        errors = context.get("validation_errors", [])
        
        suggestions = []
        
        # Section-specific suggestions
        if current_section == "metadata":
            suggestions.extend([
                "What fields are required in metadata?",
                "Help me choose a contract ID",
                "Explain semantic versioning"
            ])
        elif current_section == "scheduling":
            suggestions.extend([
                "What scheduling options are available?",
                "How do I set up a daily schedule?",
                "Explain cron expressions"
            ])
        elif current_section == "technical_ingestion":
            suggestions.extend([
                "What data sources are supported?",
                "How do I configure a database connection?",
                "Explain source vs target"
            ])
        elif current_section == "functional_ingestion":
            suggestions.extend([
                "What's the difference between snapshot and accumulation?",
                "When should I use incremental mode?",
                "How do I configure data transformation?"
            ])
        
        # Error-based suggestions
        if errors:
            suggestions.insert(0, "Help me fix these validation errors")
        
        # Progress-based suggestions
        if not completed:
            suggestions.insert(0, "Walk me through creating my first contract")
        elif len(completed) == 5:
            suggestions.insert(0, "How do I export my contract?")
        
        return suggestions[:5]  # Limit to 5 suggestions


def render_persistent_chat_sidebar(
    agent,
    context: Optional[Dict[str, Any]] = None
) -> None:
    """Render persistent chat sidebar.
    
    :param agent: ODCS Agent instance
    :param context: Application context
    """
    chat_component = StreamingChatComponent(agent)
    chat_component.render_chat_interface(context)
