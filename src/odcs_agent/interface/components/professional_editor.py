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
    Render professional IDE with compact Santander-branded layout.

    :param session_data: Current session data
    :param agent: AI agent instance
    :param agent_status: Agent initialization status
    :returns: Action dictionary or None
    """
    # Show loading animation if agent is initializing
    if agent_status == "initializing":
        _render_agent_loading_animation()
        return None
    
    # Santander-branded header (compact)
    action = _render_santander_header(session_data)
    if action:
        return action
    
    # Main layout: editor (55%) + chat (45%) with visible separation
    editor_col, chat_col = st.columns([55, 45], gap="medium")
    
    with editor_col:
        _render_editor_section(session_data)
    
    with chat_col:
        # Add visible container for chat
        st.markdown(
            """
            <div style="
                background: white;
                border: 2px solid #EC0000;
                border-radius: 8px;
                padding: 0.5rem;
                min-height: 700px;
            ">
            </div>
            """,
            unsafe_allow_html=True
        )
        render_native_chat(session_data, agent, agent_status)
    
    return None


def _render_santander_header(session_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    """Render compact Santander-branded header with session management."""
    # Santander header with corporate colors
    st.markdown(
        """
        <div style="
            background: linear-gradient(90deg, #EC0000 0%, #C00000 100%);
            padding: 0.75rem 1.5rem;
            margin: -1rem -1rem 1rem -1rem;
            box-shadow: 0 2px 8px rgba(236, 0, 0, 0.2);
            display: flex;
            align-items: center;
            justify-content: space-between;
        ">
            <div style="display: flex; align-items: center; gap: 1rem;">
                <div style="
                    color: white;
                    font-size: 1.4rem;
                    font-weight: 700;
                    letter-spacing: 0.5px;
                ">
                    ODCS IDE
                </div>
                <div style="
                    color: rgba(255,255,255,0.85);
                    font-size: 0.85rem;
                    border-left: 2px solid rgba(255,255,255,0.3);
                    padding-left: 1rem;
                ">
                    DataContract Development
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )
    
    # Compact session info and actions bar
    col1, col2, col3, col4, col5, col6, col7 = st.columns([4, 1, 1, 1, 1, 1, 1])
    
    with col1:
        session_name = session_data.get("name", "Untitled")
        last_saved = session_data.get("last_saved", "Never")
        st.markdown(
            f"""<div style="padding: 0.25rem 0;">
                <div style="font-weight: 600; font-size: 0.95rem;">{session_name}</div>
                <div style="font-size: 0.75rem; color: #666;">Last saved: {last_saved}</div>
            </div>""",
            unsafe_allow_html=True
        )
    
    with col2:
        completion = session_data.get("completion_percentage", 0)
        st.metric("Progress", f"{completion}%", label_visibility="collapsed")
    
    with col3:
        if st.button("💾 Save", use_container_width=True, key="save_btn"):
            st.session_state.manual_save = True
    
    with col4:
        if st.button("📤 Export", use_container_width=True, key="export_btn"):
            st.session_state.show_export = True
    
    with col5:
        if st.button("✓ Validate", use_container_width=True, key="validate_btn"):
            st.session_state.trigger_validation = True
    
    with col6:
        if st.button("⚙️ Settings", use_container_width=True, key="settings_btn"):
            st.session_state.show_settings = True
    
    with col7:
        if st.button("✕ Close", use_container_width=True, key="close_btn"):
            return {"action": "close_session"}
    
    # Thin divider
    st.markdown(
        '<div style="border-top: 1px solid #e0e0e0; margin: 0.5rem 0;"></div>',
        unsafe_allow_html=True
    )
    return None


def _render_editor_section(session_data: Dict[str, Any]) -> None:
    """Render compact editor section with inline controls."""
    # Compact editor header with inline controls
    col1, col2, col3 = st.columns([3, 2, 2])
    
    with col1:
        st.markdown("**📝 Contract Editor**")
    
    with col2:
        current_format = session_data.get("format", "yaml")
        format_option = st.selectbox(
            "Format",
            options=["yaml", "json"],
            index=0 if current_format == "yaml" else 1,
            key="format_selector",
            label_visibility="collapsed"
        )
    
    with col3:
        # Editor stats inline
        line_count = len(session_data.get("content", "").split('\n'))
        word_count = len(session_data.get("content", "").split())
        size_bytes = len(session_data.get("content", "").encode('utf-8'))
        
        if size_bytes < 1024:
            size_str = f"{size_bytes}B"
        elif size_bytes < 1024 * 1024:
            size_str = f"{size_bytes / 1024:.0f}KB"
        else:
            size_str = f"{size_bytes / (1024 * 1024):.1f}MB"
        
        st.caption(f"Lines: {line_count} | Words: {word_count} | {size_str}")
    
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
    
    # Compact code editor (increased height for no-scroll experience)
    updated_content = st.text_area(
        "Contract Content",
        value=current_content,
        height=650,
        key="code_editor",
        label_visibility="collapsed",
        placeholder="# Start typing your ODCS DataContract here...\n# Use YAML or JSON format"
    )
    
    # Update session if changed
    if updated_content != current_content:
        session_data["content"] = updated_content
        session_data["has_unsaved_changes"] = True
    
    # Compact validation status
    if session_data.get("has_unsaved_changes"):
        st.caption("⚠️ Unsaved changes")
    
    # Validation panel (compact) - check session state for live validation
    if st.session_state.get("live_validation", True) or st.session_state.get("trigger_validation"):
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
