"""
Professional IDE editor component with clean layout.

Provides YAML/JSON editing with validation in a VSCode-style interface.
"""

import json
import logging
from typing import Any, Dict, Optional

import streamlit as st
import yaml

from .native_chat import render_native_chat

logger = logging.getLogger(__name__)


def _render_agent_loading_animation() -> None:
    """Render professional loading animation for agent initialization."""
    st.markdown(
        """
        <style>
        @keyframes pulse {
            0%, 100% { opacity: 0.4; }
            50% { opacity: 1; }
        }
        
        .loading-container {
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            min-height: 60vh;
            text-align: center;
        }
        
        .loading-box {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            padding: 3rem 4rem;
            border-radius: 16px;
            box-shadow: 0 8px 32px rgba(102, 126, 234, 0.3);
        }
        
        .loading-title {
            color: white;
            font-size: 1.8rem;
            font-weight: 600;
            margin-bottom: 1.5rem;
        }
        
        .loading-dots {
            display: flex;
            gap: 12px;
            justify-content: center;
            margin-top: 1.5rem;
        }
        
        .loading-dot {
            width: 12px;
            height: 12px;
            background-color: white;
            border-radius: 50%;
            animation: pulse 1.4s ease-in-out infinite;
        }
        
        .loading-dot:nth-child(2) {
            animation-delay: 0.2s;
        }
        
        .loading-dot:nth-child(3) {
            animation-delay: 0.4s;
        }
        
        .loading-message {
            color: rgba(255, 255, 255, 0.9);
            font-size: 1rem;
            margin-top: 1rem;
        }
        </style>
        
        <div class="loading-container">
            <div class="loading-box">
                <div class="loading-title">Connecting to AI Assistant</div>
                <div class="loading-message">Initializing agent and loading knowledge base...</div>
                <div class="loading-dots">
                    <div class="loading-dot"></div>
                    <div class="loading-dot"></div>
                    <div class="loading-dot"></div>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )


def render_professional_ide(
    session_data: Dict[str, Any],
    agent: Any,
    agent_status: str
) -> Optional[Dict[str, Any]]:
    """
    Render professional IDE with editor and chat.

    :param session_data: Current session data
    :param agent: AI agent instance
    :param agent_status: Agent initialization status
    :returns: Action dictionary or None
    """
    # Show loading animation if agent is initializing
    if agent_status == "initializing":
        _render_agent_loading_animation()
        return None
    
    # Top toolbar
    action = _render_toolbar(session_data)
    if action:
        return action
    
    # Main layout: editor (65%) + chat (35%)
    editor_col, chat_col = st.columns([65, 35], gap="large")
    
    with editor_col:
        _render_editor_section(session_data)
    
    with chat_col:
        render_native_chat(session_data, agent, agent_status)
    
    return None


def _render_toolbar(session_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    """Render top toolbar with session info and actions."""
    # Elegant header container
    st.markdown(
        """
        <div style="
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            padding: 1.5rem;
            border-radius: 8px;
            margin-bottom: 1.5rem;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        ">
            <div style="color: white; font-size: 1.5rem; font-weight: 600;">
                ODCS IDE
            </div>
            <div style="color: rgba(255,255,255,0.9); font-size: 0.9rem; margin-top: 0.25rem;">
                Professional DataContract Development Environment
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )
    
    # Session info and actions bar
    col1, col2, col3, col4, col5, col6 = st.columns([3, 1, 1, 1, 1, 1])
    
    with col1:
        session_name = session_data.get("name", "Untitled")
        st.markdown(f"**{session_name}**")
        last_saved = session_data.get("last_saved", "Never")
        st.caption(f"Last saved: {last_saved}")
    
    with col2:
        completion = session_data.get("completion_percentage", 0)
        st.metric("Progress", f"{completion}%")
    
    with col3:
        if st.button("Save", use_container_width=True, key="save_btn"):
            st.session_state.manual_save = True
    
    with col4:
        if st.button("Export", use_container_width=True, key="export_btn"):
            st.session_state.show_export = True
    
    with col5:
        if st.button("Settings", use_container_width=True, key="settings_btn"):
            st.session_state.show_settings = True
    
    with col6:
        if st.button("Close", use_container_width=True, key="close_btn"):
            return {"action": "close_session"}
    
    st.markdown("---")
    return None


def _render_editor_section(session_data: Dict[str, Any]) -> None:
    """Render editor section with format selector and validation."""
    # Editor header
    st.markdown("### Contract Editor")
    
    # Format selector and actions
    col1, col2, col3, col4 = st.columns([2, 2, 1, 1])
    
    with col1:
        current_format = session_data.get("format", "yaml")
        format_option = st.selectbox(
            "Format",
            options=["yaml", "json"],
            index=0 if current_format == "yaml" else 1,
            key="format_selector"
        )
    
    with col2:
        live_validation = st.checkbox(
            "Live Validation",
            value=st.session_state.get("live_validation", True),
            key="live_validation_toggle"
        )
    
    with col3:
        if st.button("Validate", use_container_width=True, key="validate_btn"):
            st.session_state.trigger_validation = True
    
    with col4:
        if st.button("Format", use_container_width=True, key="format_btn"):
            st.session_state.trigger_format = True
    
    st.markdown("")  # Spacing
    
    # Enhanced code editor styling
    st.markdown(
        """
        <style>
        /* Enhanced code editor */
        .stTextArea textarea {
            font-family: 'Fira Code', 'Consolas', 'Monaco', 'Courier New', monospace !important;
            font-size: 14px !important;
            line-height: 1.6 !important;
            background-color: #1e1e1e !important;
            color: #d4d4d4 !important;
            border: 1px solid #3c3c3c !important;
            border-radius: 8px !important;
            padding: 16px !important;
            tab-size: 2;
        }

        /* Fix placeholder visibility */
        .stTextArea textarea::placeholder {
            color: #6c757d !important;
            opacity: 0.8 !important;
        }

        /* Syntax highlighting colors for dark theme */
        .stTextArea textarea::selection {
            background-color: #264f78;
        }

        /* Line numbers effect with background */
        .stTextArea {
            position: relative;
        }

        .stTextArea textarea:focus {
            border-color: #667eea !important;
            box-shadow: 0 0 0 2px rgba(102, 126, 234, 0.2) !important;
            outline: none !important;
        }

        /* Scrollbar for editor */
        .stTextArea textarea::-webkit-scrollbar {
            width: 12px;
            height: 12px;
        }

        .stTextArea textarea::-webkit-scrollbar-track {
            background: #1e1e1e;
        }

        .stTextArea textarea::-webkit-scrollbar-thumb {
            background: #424242;
            border-radius: 6px;
        }

        .stTextArea textarea::-webkit-scrollbar-thumb:hover {
            background: #4e4e4e;
        }

        /* Editor container */
        .editor-container {
            background-color: #1e1e1e;
            border-radius: 8px;
            padding: 8px;
            border: 1px solid #3c3c3c;
            margin-bottom: 1rem;
        }

        .editor-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 8px 12px;
            background-color: #252526;
            border-radius: 6px 6px 0 0;
            margin-bottom: 8px;
        }

        .editor-title {
            color: #cccccc;
            font-size: 0.85rem;
            font-weight: 500;
        }

        .editor-info {
            color: #858585;
            font-size: 0.75rem;
        }
        </style>
        """,
        unsafe_allow_html=True
    )
    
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
    
    # Editor info bar with enhanced information
    line_count = len(current_content.split('\n')) if current_content else 0
    word_count = len(current_content.split()) if current_content else 0

    # Calculate file size
    size_bytes = len(current_content.encode('utf-8'))
    if size_bytes < 1024:
        size_str = f"{size_bytes} B"
    elif size_bytes < 1024 * 1024:
        size_str = f"{size_bytes / 1024:.1f} KB"
    else:
        size_str = f"{size_bytes / (1024 * 1024):.1f} MB"

    st.markdown(
        f"""
        <div class="editor-header">
            <div class="editor-title">
                {format_option.upper()} Editor
            </div>
            <div class="editor-info">
                Lines: {line_count} | Words: {word_count} | Size: {size_str}
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )
    
    # Code editor with enhanced styling
    updated_content = st.text_area(
        "Contract Content",
        value=current_content,
        height=600,
        key="code_editor",
        label_visibility="collapsed",
        placeholder="# Start typing your ODCS DataContract here...\n# Use YAML or JSON format"
    )
    
    # Update session if changed
    if updated_content != current_content:
        session_data["content"] = updated_content
        session_data["has_unsaved_changes"] = True
    
    # Show unsaved indicator
    if session_data.get("has_unsaved_changes"):
        st.caption("⚠ Unsaved changes")
    
    # Validation panel
    if live_validation or st.session_state.get("trigger_validation"):
        st.markdown("---")
        st.markdown("#### Validation Results")
        _render_validation(updated_content, format_option)
        st.session_state.trigger_validation = False


def _render_validation(content: str, format_type: str) -> None:
    """Render comprehensive validation results (JSON/YAML + Pydantic)."""
    if not content.strip():
        st.info("Editor is empty")
        return
    
    validation_steps = []
    
    # Step 1: Parse JSON/YAML
    st.markdown("**Step 1: Format Validation**")
    try:
        if format_type == "yaml":
            data = yaml.safe_load(content)
            st.success(f"✅ Valid {format_type.upper()} format")
            validation_steps.append(("format", True, None))
        else:
            data = json.loads(content)
            st.success(f"✅ Valid {format_type.upper()} format")
            validation_steps.append(("format", True, None))
        
        if not data:
            st.warning("Content is empty after parsing")
            return
    
    except yaml.YAMLError as e:
        st.error(f"❌ YAML parsing error: {e}")
        validation_steps.append(("format", False, str(e)))
        return
    except json.JSONDecodeError as e:
        st.error(f"❌ JSON parsing error: {e}")
        validation_steps.append(("format", False, str(e)))
        return
    except Exception as e:
        st.error(f"❌ Parsing error: {e}")
        validation_steps.append(("format", False, str(e)))
        return
    
    st.markdown("")  # Spacing
    
    # Step 2: Pydantic Validation
    st.markdown("**Step 2: ODCS Schema Validation (Pydantic)**")
    
    try:
        from ...models.validators import DataContractValidator
        
        # Create validator and validate
        validator = DataContractValidator(**data)
        result = validator.validate_full()
        
        if result.is_valid:
            st.success("✅ Valid ODCS DataContract")
            validation_steps.append(("pydantic", True, None))
            
            # Show warnings if any
            if result.warnings:
                with st.expander(f"⚠️ {len(result.warnings)} Warning(s)"):
                    for warning in result.warnings:
                        st.markdown(f"- **{warning.field}**: {warning.message}")
        else:
            st.error(f"❌ {len(result.errors)} Validation Error(s)")
            validation_steps.append(("pydantic", False, result.errors))
            
            # Show detailed errors
            with st.expander("Error Details", expanded=True):
                for error in result.errors:
                    st.markdown(f"""
**Field**: `{error.field}`  
**Error**: {error.message}  
**Expected**: {error.expected_type}  
**Current**: {str(error.current_value)[:100]}
                    """)
            
            # Show warnings if any
            if result.warnings:
                with st.expander(f"⚠️ {len(result.warnings)} Warning(s)"):
                    for warning in result.warnings:
                        st.markdown(f"- **{warning.field}**: {warning.message}")
    
    except Exception as e:
        # Pydantic validation error - extract details
        st.error("❌ Pydantic Validation Failed")
        validation_steps.append(("pydantic", False, str(e)))
        
        from pydantic import ValidationError
        
        if isinstance(e, ValidationError):
            with st.expander("Pydantic Error Details", expanded=True):
                for err in e.errors():
                    field_path = " → ".join(str(loc) for loc in err['loc'])
                    st.markdown(f"""
**Field**: `{field_path}`  
**Error**: {err['msg']}  
**Type**: {err['type']}  
**Input**: {str(err.get('input', 'N/A'))[:100]}
                    """)
        else:
            with st.expander("Error Details", expanded=True):
                st.code(str(e))
    
    st.markdown("")  # Spacing
    
    # Summary
    st.markdown("**Validation Summary**")
    format_ok = validation_steps[0][1] if len(validation_steps) > 0 else False
    pydantic_ok = validation_steps[1][1] if len(validation_steps) > 1 else False
    
    if format_ok and pydantic_ok:
        st.success("🎉 Contract is valid and ready to use!")
    elif format_ok and not pydantic_ok:
        st.warning("Format is valid but ODCS schema validation failed. Fix the errors above.")
    else:
        st.error("Validation failed. Fix the errors above.")


def _convert_format(content: str, from_format: str, to_format: str) -> str:
    """Convert between YAML and JSON."""
    if not content.strip():
        return content
    
    try:
        if from_format == "yaml":
            data = yaml.safe_load(content)
        else:
            data = json.loads(content)
        
        if to_format == "yaml":
            return yaml.dump(data, default_flow_style=False, sort_keys=False)
        
        return json.dumps(data, indent=2)
    
    except Exception as e:
        logger.error("Format conversion failed: %s", e)
        st.error(f"Failed to convert format: {e}")
        return content
