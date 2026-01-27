"""
Chat interface component for ODCS Agent interaction.

Provides a conversational interface for users to interact with the ODCS Agent
for guidance, validation, and assistance with DataContract creation.
"""

from typing import List, Dict, Any, Optional
import streamlit as st
from datetime import datetime

from ...models.system_models import ExperienceLevel, ODCSSection, AgentResponse


def render_chat_interface(
    agent,
    current_section: Optional[str] = None,
    current_data: Optional[Dict[str, Any]] = None,
    experience_level: ExperienceLevel = ExperienceLevel.INTERMEDIATE
) -> None:
    """
    Render an enhanced chat interface with superior UX for agent interaction.
    
    Args:
        agent: ODCS Agent instance
        current_section: Currently active section
        current_data: Current section data for context
        experience_level: User's experience level
    """
    # Enhanced header with context awareness
    if current_section:
        section_display = current_section.replace('_', ' ').title()
        st.markdown(f"### 💬 ODCS Assistant - {section_display} Section")
        
        # Show progress indicator
        progress = _calculate_section_progress(current_data or {}, current_section)
        if progress > 0:
            st.progress(progress, text=f"Section Progress: {int(progress * 100)}%")
    else:
        st.markdown("### 💬 ODCS Assistant")
    
    # Initialize enhanced chat history
    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []
        welcome_msg = _get_enhanced_welcome_message(experience_level, current_section)
        st.session_state.chat_history.append({
            "role": "assistant",
            "content": welcome_msg,
            "timestamp": datetime.now().isoformat(),
            "message_type": "welcome"
        })
    
    # Smart context updates - refresh welcome if section changes
    if "last_section" not in st.session_state:
        st.session_state.last_section = current_section
    elif st.session_state.last_section != current_section:
        st.session_state.last_section = current_section
        # Add section transition message
        if current_section:
            transition_msg = f"🎯 Great! I see you're now working on the **{current_section.replace('_', ' ').title()}** section. I'm here to help you configure this part of your DataContract. What would you like to know?"
            st.session_state.chat_history.append({
                "role": "assistant",
                "content": transition_msg,
                "timestamp": datetime.now().isoformat(),
                "message_type": "section_transition"
            })
    
    # Enhanced chat display with better UX
    chat_container = st.container()
    with chat_container:
        for i, message in enumerate(st.session_state.chat_history):
            _render_enhanced_chat_message(message, i)
    
    # Smart quick actions based on context
    st.markdown("---")
    _render_intelligent_quick_actions(agent, current_section, current_data, experience_level)
    
    # Enhanced chat input with smart suggestions
    _render_enhanced_chat_input(agent, current_section, current_data, experience_level)


def _get_enhanced_welcome_message(experience_level: ExperienceLevel, current_section: Optional[str] = None) -> str:
    """Get enhanced welcome message based on experience level and context."""
    base_messages = {
        ExperienceLevel.BEGINNER: (
            "👋 **Welcome to your ODCS DataContract journey!**\n\n"
            "I'm your personal ODCS Assistant, and I'm excited to help you create your first DataContract! "
            "Think of me as your friendly guide who will walk you through each step.\n\n"
            "**What I can help you with:**\n"
            "• 📝 Explaining each field in simple terms\n"
            "• ✅ Checking your work as you go\n"
            "• 💡 Suggesting values when you're stuck\n"
            "• 🎯 Keeping you on track with next steps\n\n"
            "Don't worry about making mistakes - that's how we learn! Just ask me anything, and I'll help you out. 😊"
        ),
        ExperienceLevel.INTERMEDIATE: (
            "Hello! 👋 I'm your ODCS Assistant, ready to help you build a robust DataContract.\n\n"
            "I can assist with validation, provide best practices, suggest field values, and help troubleshoot any issues. "
            "I'll adapt my guidance to your needs as we work together.\n\n"
            "**Quick tips:**\n"
            "• Use the quick action buttons for common tasks\n"
            "• Ask me to validate your work anytime\n"
            "• I can explain the reasoning behind ODCS requirements\n\n"
            "What would you like to work on first?"
        ),
        ExperienceLevel.ADVANCED: (
            "Welcome! 🚀 I'm your ODCS expert assistant, ready to provide detailed technical guidance.\n\n"
            "I can help with advanced configurations, optimization strategies, compliance requirements, "
            "and integration patterns for complex data architectures.\n\n"
            "**Advanced capabilities:**\n"
            "• Deep validation with detailed error analysis\n"
            "• Performance and scalability recommendations\n"
            "• Integration patterns for enterprise environments\n"
            "• Compliance and governance best practices\n\n"
            "How can I assist with your DataContract today?"
        )
    }
    
    message = base_messages.get(experience_level, base_messages[ExperienceLevel.INTERMEDIATE])
    
    # Add section-specific context if available
    if current_section:
        section_name = current_section.replace('_', ' ').title()
        message += f"\n\n🎯 I see you're working on the **{section_name}** section. Perfect place to start!"
    
    return message


def _calculate_section_progress(data: Dict[str, Any], section: str) -> float:
    """Calculate progress for the current section."""
    if not data:
        return 0.0
    
    required_fields = {
        'metadata': ['id', 'version', 'owner', 'contact'],
        'scheduling': ['scheduler'],
        'technical_ingestion': ['source', 'target'],
        'functional_ingestion': ['ingestion']
    }
    
    section_fields = required_fields.get(section, [])
    if not section_fields:
        return 0.0
    
    completed = sum(1 for field in section_fields if field in data and data[field])
    return completed / len(section_fields)


def _render_enhanced_chat_message(message: Dict[str, Any], message_index: int) -> None:
    """Render a chat message with enhanced UX and visual improvements."""
    role = message["role"]
    content = message["content"]
    timestamp = message.get("timestamp", "")
    message_type = message.get("message_type", "normal")
    
    if role == "user":
        with st.chat_message("user", avatar="👤"):
            st.markdown(content)
            if timestamp:
                st.caption(f"🕒 {_format_timestamp(timestamp)}")
    else:
        # Choose avatar based on message type
        avatar = "🤖"
        if message_type == "welcome":
            avatar = "👋"
        elif message_type == "validation":
            avatar = "🔍"
        elif message_type == "success":
            avatar = "🎉"
        elif message_type == "error":
            avatar = "🛠️"
        
        with st.chat_message("assistant", avatar=avatar):
            st.markdown(content)
            
            # Enhanced suggestions display
            if "suggestions" in message and message["suggestions"]:
                with st.expander("💡 Smart Suggestions", expanded=False):
                    for i, suggestion in enumerate(message["suggestions"]):
                        col1, col2 = st.columns([0.1, 0.9])
                        with col1:
                            st.markdown(f"**{i+1}.**")
                        with col2:
                            st.markdown(suggestion)
            
            # Enhanced validation results
            if "validation_results" in message and message["validation_results"]:
                validation = message["validation_results"]
                if validation.get("is_valid"):
                    st.success("✅ **Validation Passed!** Your configuration looks great.")
                else:
                    with st.expander("🔍 Validation Details", expanded=True):
                        st.error("**Issues Found:**")
                        for error in validation.get("errors", []):
                            field = error.get('field', 'Unknown')
                            msg = error.get('message', 'Unknown error')
                            st.markdown(f"• **{field}**: {msg}")
            
            # Next steps display
            if "next_steps" in message and message["next_steps"]:
                with st.expander("🎯 Suggested Next Steps", expanded=False):
                    for step in message["next_steps"]:
                        st.markdown(f"• {step}")
            
            if timestamp:
                st.caption(f"🕒 {_format_timestamp(timestamp)}")


def _render_intelligent_quick_actions(
    agent, 
    current_section: Optional[str], 
    current_data: Optional[Dict[str, Any]],
    experience_level: ExperienceLevel
) -> None:
    """Render intelligent quick action buttons that adapt to context and user level."""
    if not current_section:
        st.markdown("**🚀 Getting Started:**")
        col1, col2 = st.columns(2)
        with col1:
            if st.button("📋 Show Me Templates", use_container_width=True):
                _handle_template_showcase(agent)
        with col2:
            if st.button("❓ How Does ODCS Work?", use_container_width=True):
                _handle_odcs_explanation(agent, experience_level)
        return
    
    st.markdown("**⚡ Quick Actions:**")
    
    # Adaptive button layout based on experience level
    if experience_level == ExperienceLevel.BEGINNER:
        col1, col2 = st.columns(2)
        with col1:
            if st.button("🔍 Check My Work", use_container_width=True):
                _handle_validation_request(agent, current_section, current_data or {})
        with col2:
            if st.button("What Should I Do Next?", use_container_width=True):
                _handle_next_steps_request(agent, current_section, current_data or {})
        
        col3, col4 = st.columns(2)
        with col3:
            if st.button("📋 Show Me an Example", use_container_width=True):
                _handle_example_request(agent, current_section)
        with col4:
            if st.button("❓ Explain This Section", use_container_width=True):
                _handle_section_explanation(agent, current_section, experience_level)
    
    else:  # Intermediate/Advanced
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            if st.button("🔍 Validate", use_container_width=True):
                _handle_validation_request(agent, current_section, current_data or {})
        
        with col2:
            if st.button("Optimize", use_container_width=True):
                _handle_optimization_request(agent, current_section, current_data or {})
        
        with col3:
            if st.button("📋 Examples", use_container_width=True):
                _handle_example_request(agent, current_section)
        
        with col4:
            if st.button("Best Practices", use_container_width=True):
                _handle_best_practices_request(agent, current_section)


def _render_enhanced_chat_input(
    agent,
    current_section: Optional[str],
    current_data: Optional[Dict[str, Any]],
    experience_level: ExperienceLevel
) -> None:
    """Render enhanced chat input with smart suggestions and context awareness."""
    
    # Smart placeholder based on context
    if current_section:
        section_name = current_section.replace('_', ' ').title()
        if experience_level == ExperienceLevel.BEGINNER:
            placeholder = f"Ask me anything about the {section_name} section... (e.g., 'What is the ID field?')"
        else:
            placeholder = f"Ask about {section_name} configuration, validation, or best practices..."
    else:
        placeholder = "Ask me anything about ODCS DataContracts..."
    
    # Enhanced input with suggestions
    user_input = st.chat_input(
        placeholder=placeholder,
        key="enhanced_chat_input"
    )
    
    if user_input:
        _handle_enhanced_user_input(agent, user_input, current_section, current_data, experience_level)


def _handle_enhanced_user_input(
    agent,
    user_input: str,
    current_section: Optional[str],
    current_data: Optional[Dict[str, Any]],
    experience_level: ExperienceLevel
) -> None:
    """Handle user input with enhanced processing and UX."""
    # Add user message with enhanced metadata
    st.session_state.chat_history.append({
        "role": "user",
        "content": user_input,
        "timestamp": datetime.now().isoformat(),
        "section_context": current_section,
        "experience_level": experience_level.value
    })
    
    # Enhanced context preparation
    context = {
        "current_section": current_section,
        "datacontract": st.session_state.get("datacontract", {}),
        "completed_sections": st.session_state.get("completed_sections", []),
        "experience_level": experience_level.value,
        "section_data": current_data or {},
        "chat_history_length": len(st.session_state.chat_history),
        "user_engagement_level": _calculate_user_engagement()
    }
    
    try:
        # Show enhanced thinking indicator
        with st.spinner("🤔 Analyzing your question and preparing a helpful response..."):
            response = agent.process_user_input(user_input, context)
        
        # Determine message type for better UX
        message_type = "normal"
        if "error" in response.message.lower() or "issue" in response.message.lower():
            message_type = "error"
        elif "great" in response.message.lower() or "excellent" in response.message.lower():
            message_type = "success"
        elif "valid" in response.message.lower():
            message_type = "validation"
        
        # Add enhanced agent response
        agent_message = {
            "role": "assistant",
            "content": response.message,
            "timestamp": datetime.now().isoformat(),
            "suggestions": response.suggestions,
            "next_steps": response.next_steps,
            "message_type": message_type
        }
        
        # Add validation results if available
        if hasattr(response, 'validation_results') and response.validation_results:
            agent_message["validation_results"] = {
                "is_valid": response.validation_results.is_valid,
                "errors": [
                    {"field": error.field, "message": error.message}
                    for error in response.validation_results.errors
                ]
            }
        
        st.session_state.chat_history.append(agent_message)
        
        # Auto-scroll to bottom and rerun
        st.rerun()
        
    except Exception as e:
        st.error(f"I encountered an issue while processing your request: {e}")
        # Add error recovery message
        st.session_state.chat_history.append({
            "role": "assistant",
            "content": f"I apologize for the technical difficulty. Let me try to help you in a different way. "
                      f"Could you rephrase your question or try one of the quick action buttons above?",
            "timestamp": datetime.now().isoformat(),
            "message_type": "error"
        })
        st.rerun()


def _calculate_user_engagement() -> str:
    """Calculate user engagement level based on chat history."""
    if "chat_history" not in st.session_state:
        return "new"
    
    user_messages = [msg for msg in st.session_state.chat_history if msg["role"] == "user"]
    
    if len(user_messages) == 0:
        return "new"
    elif len(user_messages) <= 3:
        return "exploring"
    elif len(user_messages) <= 10:
        return "engaged"
    else:
        return "power_user"


def _render_chat_message(message: Dict[str, Any]) -> None:
    """Render a single chat message."""
    role = message["role"]
    content = message["content"]
    timestamp = message.get("timestamp", "")
    
    if role == "user":
        with st.chat_message("user"):
            st.markdown(content)
            if timestamp:
                st.caption(f"🕒 {_format_timestamp(timestamp)}")
    else:
        with st.chat_message("assistant"):
            st.markdown(content)
            
            # Show suggestions if available
            if "suggestions" in message and message["suggestions"]:
                with st.expander("💡 Suggestions"):
                    for suggestion in message["suggestions"]:
                        st.markdown(f"• {suggestion}")
            
            # Show validation results if available
            if "validation_results" in message and message["validation_results"]:
                validation = message["validation_results"]
                if validation.get("is_valid"):
                    st.success("✅ Validation passed!")
                else:
                    st.error("❌ Validation errors found:")
                    for error in validation.get("errors", []):
                        st.error(f"**{error.get('field', 'Unknown')}**: {error.get('message', 'Unknown error')}")
            
            if timestamp:
                st.caption(f"🕒 {_format_timestamp(timestamp)}")


def _render_quick_actions(
    agent, 
    current_section: str, 
    current_data: Optional[Dict[str, Any]]
) -> None:
    """Render quick action buttons for common tasks."""
    st.markdown("**Quick Actions:**")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        if st.button("🔍 Validate Section", use_container_width=True):
            _handle_validation_request(agent, current_section, current_data or {})
    
    with col2:
        if st.button("Get Suggestions", use_container_width=True):
            _handle_suggestions_request(agent, current_section, current_data or {})
    
    with col3:
        if st.button("📋 Show Example", use_container_width=True):
            _handle_example_request(agent, current_section)
    
    with col4:
        if st.button("❓ Get Help", use_container_width=True):
            _handle_help_request(agent, current_section)


def _handle_user_input(
    agent,
    user_input: str,
    current_section: Optional[str],
    current_data: Optional[Dict[str, Any]]
) -> None:
    """Handle user input and get agent response."""
    # Add user message to chat history
    st.session_state.chat_history.append({
        "role": "user",
        "content": user_input,
        "timestamp": datetime.now().isoformat()
    })
    
    # Prepare context for agent
    context = {
        "current_section": current_section,
        "datacontract": st.session_state.get("datacontract", {}),
        "completed_sections": st.session_state.get("completed_sections", []),
        "experience_level": st.session_state.get("experience_level"),
        "section_data": current_data or {}
    }
    
    try:
        # Get agent response
        with st.spinner("🤔 Thinking..."):
            response = agent.process_user_input(user_input, context)
        
        # Add agent response to chat history
        agent_message = {
            "role": "assistant",
            "content": response.message,
            "timestamp": datetime.now().isoformat(),
            "suggestions": response.suggestions,
            "next_steps": response.next_steps
        }
        
        # Add validation results if available
        if hasattr(response, 'validation_results') and response.validation_results:
            agent_message["validation_results"] = {
                "is_valid": response.validation_results.is_valid,
                "errors": [
                    {"field": error.field, "message": error.message}
                    for error in response.validation_results.errors
                ]
            }
        
        st.session_state.chat_history.append(agent_message)
        
        # Rerun to show the new messages
        st.rerun()
        
    except Exception as e:
        st.error(f"Sorry, I encountered an error: {e}")
        # Add error message to chat history
        st.session_state.chat_history.append({
            "role": "assistant",
            "content": f"I apologize, but I encountered an error while processing your request: {e}. Please try rephrasing your question or use the quick actions above.",
            "timestamp": datetime.now().isoformat()
        })
        st.rerun()


def _handle_validation_request(agent, section: str, data: Dict[str, Any]) -> None:
    """Handle validation request for current section."""
    try:
        from ...models.system_models import ODCSSection
        
        # Convert string to enum if needed
        if isinstance(section, str):
            section_enum = getattr(ODCSSection, section.upper(), None)
            if section_enum is None:
                st.error(f"Unknown section: {section}")
                return
        else:
            section_enum = section
        
        # Validate section
        with st.spinner("🔍 Validating..."):
            result = agent.validate_section(section_enum, data)
        
        # Add validation result to chat
        if result.is_valid:
            message = f"✅ Great! Your {section.replace('_', ' ').title()} section is valid and complete."
        else:
            error_list = "\n".join([f"• **{error.field}**: {error.message}" for error in result.errors])
            message = f"❌ I found some issues in your {section.replace('_', ' ').title()} section:\n\n{error_list}"
        
        st.session_state.chat_history.append({
            "role": "assistant",
            "content": message,
            "timestamp": datetime.now().isoformat(),
            "validation_results": {
                "is_valid": result.is_valid,
                "errors": [{"field": error.field, "message": error.message} for error in result.errors]
            }
        })
        
        st.rerun()
        
    except Exception as e:
        st.error(f"Validation failed: {e}")


def _handle_suggestions_request(agent, section: str, data: Dict[str, Any]) -> None:
    """Handle suggestions request for current section."""
    try:
        # Use agent tools to analyze section and get suggestions
        if hasattr(agent, 'agent') and hasattr(agent.agent, 'tools'):
            # Use the analyze_section tool
            analysis = agent._analyze_section_tool(data, section)
            
            suggestions = analysis.get("recommendations", [])
            best_practices = analysis.get("best_practices", [])
            
            message = f"💡 Here are some suggestions for your {section.replace('_', ' ').title()} section:\n\n"
            
            if suggestions:
                message += "**Recommendations:**\n"
                for suggestion in suggestions[:3]:  # Limit to top 3
                    message += f"• {suggestion}\n"
                message += "\n"
            
            if best_practices:
                message += "**Best Practices:**\n"
                for practice in best_practices[:3]:  # Limit to top 3
                    message += f"• {practice}\n"
            
            if not suggestions and not best_practices:
                message += "Your section looks good! No specific suggestions at this time."
        else:
            message = "I can help you improve your section. What specific aspect would you like suggestions on?"
        
        st.session_state.chat_history.append({
            "role": "assistant",
            "content": message,
            "timestamp": datetime.now().isoformat()
        })
        
        st.rerun()
        
    except Exception as e:
        st.error(f"Failed to get suggestions: {e}")


def _handle_example_request(agent, section: str) -> None:
    """Handle example request for current section."""
    try:
        # Use agent tools to load template
        if hasattr(agent, 'agent') and hasattr(agent.agent, 'tools'):
            template = agent._load_template_tool("basic")
            
            if template and "template_data" in template:
                section_data = template["template_data"].get(section, {})
                
                if section_data:
                    message = f"📋 Here's an example for the {section.replace('_', ' ').title()} section:\n\n"
                    message += "```json\n"
                    import json
                    message += json.dumps(section_data, indent=2)
                    message += "\n```\n\n"
                    message += "You can use this as a starting point and modify it for your specific needs."
                else:
                    message = f"I don't have a specific example for the {section.replace('_', ' ').title()} section right now, but I can help you create one. What type of data are you working with?"
            else:
                message = "I'm having trouble loading examples right now. Can you tell me more about what you're trying to configure?"
        else:
            message = f"For the {section.replace('_', ' ').title()} section, I can help you with specific fields. What would you like to know about?"
        
        st.session_state.chat_history.append({
            "role": "assistant",
            "content": message,
            "timestamp": datetime.now().isoformat()
        })
        
        st.rerun()
        
    except Exception as e:
        st.error(f"Failed to load example: {e}")


def _handle_template_showcase(agent) -> None:
    """Handle template showcase request."""
    message = """🎨 **ODCS DataContract Templates**

I have several templates to help you get started quickly:

**📊 Basic Analytics Template**
Perfect for simple data pipelines and reporting use cases.

**🏢 Enterprise Data Template** 
Comprehensive template with advanced features for large organizations.

**🔄 Real-time Processing Template**
Optimized for streaming data and real-time analytics.

**🛡️ Compliance-Ready Template**
Includes privacy controls and audit features for regulated industries.

Which type of data project are you working on? I can recommend the best template and help you customize it!"""
    
    st.session_state.chat_history.append({
        "role": "assistant",
        "content": message,
        "timestamp": datetime.now().isoformat(),
        "message_type": "normal"
    })
    st.rerun()


def _handle_odcs_explanation(agent, experience_level: ExperienceLevel) -> None:
    """Handle ODCS explanation request based on experience level."""
    if experience_level == ExperienceLevel.BEGINNER:
        message = """📚 **What is ODCS? (Simple Explanation)**

Think of ODCS (Open Data Contract Standard) as a **recipe card for your data**! 🍳

Just like a recipe tells you:
- What ingredients you need (data sources)
- How to prepare them (data processing)
- When to cook (scheduling)
- What you'll get at the end (data outputs)

An ODCS DataContract tells your data systems:
- **Where to get data** (databases, files, APIs)
- **How to process it** (clean, transform, validate)
- **When to run** (daily, hourly, etc.)
- **Where to put the results** (data warehouse, reports)

**The 4 main sections are:**
1. 📝 **Metadata** - Basic info (like the recipe title)
2. ⏰ **Scheduling** - When to run (like cooking time)
3. 🔌 **Technical Setup** - How to connect to data sources
4. 🎯 **Data Processing** - What to do with the data

Ready to create your first DataContract? I'll guide you step by step! 😊"""
    else:
        message = """🏗️ **ODCS (Open Data Contract Standard) Overview**

ODCS is a standardized specification for defining data contracts that ensure reliable, governed data pipelines in modern data architectures.

**Key Benefits:**
- **Standardization**: Consistent contract format across teams and tools
- **Governance**: Built-in data quality, privacy, and compliance controls
- **Automation**: Machine-readable contracts enable automated pipeline generation
- **Reliability**: Clear expectations and validation rules prevent data issues

**Core Components:**
1. **Metadata**: Contract identity, versioning, and ownership
2. **Scheduling**: Execution timing and orchestration requirements
3. **Technical Ingestion**: Source connections and extraction logic
4. **Functional Ingestion**: Data transformation and processing rules
5. **Data Quality**: Validation rules and monitoring requirements

**Integration Points:**
- Works with Databricks, AWS, Airflow, and other modern data tools
- Supports both batch and streaming data patterns
- Enables GitOps workflows for data pipeline management

How can I help you implement ODCS for your specific use case?"""
    
    st.session_state.chat_history.append({
        "role": "assistant",
        "content": message,
        "timestamp": datetime.now().isoformat(),
        "message_type": "normal"
    })
    st.rerun()


def _handle_next_steps_request(agent, section: str, data: Dict[str, Any]) -> None:
    """Handle next steps request with personalized guidance."""
    section_name = section.replace('_', ' ').title()
    
    # Analyze current progress
    progress = _calculate_section_progress(data, section)
    
    if progress == 0:
        message = f"""🎯 **Next Steps for {section_name}**

Great question! Let's get you started with the {section_name} section.

**Here's what I recommend:**

1. **Start with the basics** - I'll help you fill in the required fields first
2. **Use examples** - I can show you what other people typically put here
3. **Validate as you go** - We'll check your work to make sure everything looks good

**Ready to begin?** Try asking me:
- "What fields do I need to fill out?"
- "Show me an example for this section"
- "What should I put in the [field name] field?"

I'm here to help every step of the way! 😊"""
    
    elif progress < 0.5:
        message = f"""🚀 **You're Making Progress on {section_name}!**

I can see you've started working on this section. Here's what I suggest next:

**Complete the remaining required fields:**
- Check which fields still need values
- I can suggest appropriate values for your use case
- Validate your current configuration

**Want me to:**
- Review what you have so far?
- Help with a specific field?
- Show you best practices for this section?

Just ask, and I'll help you move forward! 💪"""
    
    else:
        message = f"""🎉 **Excellent Progress on {section_name}!**

You're doing great! Your {section_name} section is looking solid.

**Suggested next steps:**
1. **Validate your configuration** - Let's make sure everything is correct
2. **Review best practices** - I can suggest optimizations
3. **Move to the next section** - Ready for the next part of your DataContract?

**Or if you want to perfect this section:**
- Ask me to review your configuration
- Get suggestions for optimization
- Learn about advanced features

What would you like to focus on next? 🚀"""
    
    st.session_state.chat_history.append({
        "role": "assistant",
        "content": message,
        "timestamp": datetime.now().isoformat(),
        "message_type": "normal"
    })
    st.rerun()


def _handle_section_explanation(agent, section: str, experience_level: ExperienceLevel) -> None:
    """Handle section explanation request."""
    section_name = section.replace('_', ' ').title()
    
    explanations = {
        'metadata': {
            'beginner': """📝 **Understanding the Metadata Section**

Think of metadata as your DataContract's **ID card**! 🆔

**What it contains:**
- **ID**: A unique name for your contract (like "customer-data-pipeline")
- **Version**: Which version this is (like "1.0.0")
- **Owner**: Who's responsible for this (your team name)
- **Contact**: Email address for questions or issues
- **Description**: What this contract does in plain English

**Why it matters:**
- Helps people find and understand your data
- Tracks changes over time with versions
- Shows who to contact if something goes wrong
- Makes your data discoverable and manageable

It's like putting a label on a jar - you want to know what's inside and who made it! 😊""",
            
            'advanced': """🏗️ **Metadata Section: Contract Governance Foundation**

The metadata section establishes the governance framework for your DataContract:

**Core Components:**
- **api_version**: ODCS specification version (semantic versioning)
- **kind**: Contract type identifier (always "DataContract")
- **id**: Globally unique contract identifier (DNS-style naming recommended)
- **version**: Contract version (semantic versioning with breaking change semantics)
- **status**: Lifecycle stage (draft/active/deprecated)
- **owner**: Responsible team/service (maps to organizational structure)
- **contact**: Operational contact (monitored email/Slack channel)

**Advanced Considerations:**
- Use hierarchical naming for contract IDs (domain.team.product.contract)
- Implement version compatibility matrices for dependent contracts
- Integrate with service catalogs and data lineage systems
- Consider automated metadata enrichment from CI/CD pipelines

**Governance Integration:**
- Links to data classification and privacy frameworks
- Enables automated compliance checking
- Supports contract dependency analysis"""
        }
    }
    
    level_key = 'beginner' if experience_level == ExperienceLevel.BEGINNER else 'advanced'
    message = explanations.get(section, {}).get(level_key, f"Let me explain the {section_name} section for you...")
    
    st.session_state.chat_history.append({
        "role": "assistant",
        "content": message,
        "timestamp": datetime.now().isoformat(),
        "message_type": "normal"
    })
    st.rerun()


def _handle_optimization_request(agent, section: str, data: Dict[str, Any]) -> None:
    """Handle optimization request for current section."""
    try:
        if hasattr(agent, '_analyze_section_tool'):
            analysis = agent._analyze_section_tool(data, section)
            
            recommendations = analysis.get("recommendations", [])
            best_practices = analysis.get("best_practices", [])
            issues = analysis.get("potential_issues", [])
            
            message = f"🚀 **Optimization Analysis for {section.replace('_', ' ').title()}**\n\n"
            
            if recommendations:
                message += "**🎯 Specific Recommendations:**\n"
                for rec in recommendations[:3]:
                    message += f"• {rec}\n"
                message += "\n"
            
            if best_practices:
                message += "**✨ Best Practices:**\n"
                for practice in best_practices[:3]:
                    message += f"• {practice}\n"
                message += "\n"
            
            if issues:
                message += "**⚠️ Potential Issues:**\n"
                for issue in issues:
                    message += f"• {issue}\n"
                message += "\n"
            
            if not recommendations and not best_practices and not issues:
                message += "Your configuration looks well-optimized! 🎉\n\n"
                message += "Consider these general optimization areas:\n"
                message += "• Performance tuning for your specific data volume\n"
                message += "• Cost optimization for cloud resources\n"
                message += "• Monitoring and alerting setup"
        else:
            message = f"I can help optimize your {section.replace('_', ' ').title()} section. What specific aspect would you like to improve - performance, cost, reliability, or maintainability?"
        
        st.session_state.chat_history.append({
            "role": "assistant",
            "content": message,
            "timestamp": datetime.now().isoformat(),
            "message_type": "normal"
        })
        st.rerun()
        
    except Exception as e:
        st.error(f"Failed to analyze optimization opportunities: {e}")


def _handle_best_practices_request(agent, section: str) -> None:
    """Handle best practices request for current section."""
    section_name = section.replace('_', ' ').title()
    
    practices = {
        'metadata': [
            "🏷️ Use descriptive, hierarchical IDs (e.g., 'analytics.customer.profile.v1')",
            "📊 Include comprehensive descriptions that explain business value",
            "🔄 Follow semantic versioning strictly (major.minor.patch)",
            "👥 Ensure contact information is actively monitored",
            "🏢 Align owner field with your organization's team structure",
            "📝 Add meaningful tags for discoverability and categorization"
        ],
        'scheduling': [
            "⏰ Set realistic execution windows based on data freshness needs",
            "🔄 Implement exponential backoff for retry strategies",
            "⚡ Configure appropriate timeouts to prevent resource waste",
            "📊 Monitor execution patterns and adjust schedules accordingly",
            "🎯 Use dependency management to ensure proper execution order",
            "🛡️ Plan for maintenance windows and holiday schedules"
        ],
        'technical_ingestion': [
            "🔐 Use secure credential management (never hardcode secrets)",
            "🏊 Implement connection pooling for database sources",
            "📈 Design for scalability with partitioning strategies",
            "🔄 Plan for schema evolution and backward compatibility",
            "⚡ Optimize query patterns for source system performance",
            "📊 Monitor source system health and data quality"
        ],
        'functional_ingestion': [
            "🎯 Choose incremental processing when possible for efficiency",
            "🔄 Design idempotent transformations for reliability",
            "🛡️ Implement data quality checks at ingestion boundaries",
            "📊 Plan for data lineage and audit trail requirements",
            "⚡ Optimize transformation logic for your data volume",
            "🏗️ Use appropriate data formats for downstream consumption"
        ]
    }
    
    section_practices = practices.get(section, [f"Best practices for {section_name} section"])
    
    message = f"✨ **Best Practices for {section_name}**\n\n"
    for practice in section_practices:
        message += f"{practice}\n"
    
    message += f"\n💡 **Want specific guidance?** Ask me about any of these practices, and I'll explain how to implement them in your DataContract!"
    
    st.session_state.chat_history.append({
        "role": "assistant",
        "content": message,
        "timestamp": datetime.now().isoformat(),
        "message_type": "normal"
    })
    st.rerun()


def _format_timestamp(timestamp_str: str) -> str:
    """Format timestamp for display."""
    try:
        dt = datetime.fromisoformat(timestamp_str.replace('Z', '+00:00'))
        return dt.strftime("%H:%M")
    except:
        return ""


def render_chat_sidebar() -> None:
    """Render chat controls in sidebar."""
    st.markdown("### 💬 Chat Controls")
    
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("Clear Chat", use_container_width=True):
            if "chat_history" in st.session_state:
                # Keep only the welcome message
                welcome_msg = st.session_state.chat_history[0] if st.session_state.chat_history else None
                st.session_state.chat_history = [welcome_msg] if welcome_msg else []
                st.rerun()
    
    with col2:
        if st.button("💾 Export Chat", use_container_width=True):
            if "chat_history" in st.session_state:
                chat_text = ""
                for msg in st.session_state.chat_history:
                    role = "You" if msg["role"] == "user" else "Assistant"
                    chat_text += f"{role}: {msg['content']}\n\n"
                
                st.download_button(
                    label="Download Chat History",
                    data=chat_text,
                    file_name=f"odcs_chat_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
                    mime="text/plain"
                )