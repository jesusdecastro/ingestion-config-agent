"""
IDE component for ODCS DataContract editing and validation.

Provides a full-featured IDE experience with syntax highlighting, real-time validation,
and integrated agent assistance for ODCS DataContract development.
"""

import streamlit as st
from typing import Dict, Any, Optional, Tuple
import json
import yaml
from datetime import datetime
import tempfile
from pathlib import Path

try:
    from streamlit_ace import st_ace
    ACE_AVAILABLE = True
except ImportError:
    ACE_AVAILABLE = False

from ...models.validators import DataContractValidator
from ...models.import_export import parse_and_validate, export_contract


def render_odcs_ide(
    agent,
    current_datacontract: Dict[str, Any],
    experience_level: str = "intermediate"
) -> Tuple[Dict[str, Any], bool]:
    """Render professional ODCS IDE with auto-conversion and validation.
    
    :returns: Tuple of (updated_datacontract, has_changes)
    """
    # Apply professional IDE styling
    _apply_ide_styles()
    
    st.markdown("### ODCS DataContract IDE")
    
    # Initialize IDE state
    if "ide_content" not in st.session_state:
        st.session_state.ide_content = _datacontract_to_yaml(current_datacontract)
    
    if "ide_format" not in st.session_state:
        st.session_state.ide_format = "yaml"
    
    if "ide_validation_results" not in st.session_state:
        st.session_state.ide_validation_results = None
    
    if "ide_last_valid_content" not in st.session_state:
        st.session_state.ide_last_valid_content = st.session_state.ide_content
    
    # Professional two-column layout with proper spacing
    col1, col2 = st.columns([3, 1], gap="large")
    
    with col1:
        _render_editor_panel(agent, current_datacontract)
    
    with col2:
        _render_ide_sidebar(agent, current_datacontract)
    
    # Parse and return updated datacontract
    try:
        if st.session_state.ide_format == "yaml":
            updated_contract = yaml.safe_load(st.session_state.ide_content)
        else:
            updated_contract = json.loads(st.session_state.ide_content)
        
        has_changes = updated_contract != current_datacontract
        return updated_contract or {}, has_changes
        
    except Exception as e:
        st.error(f"Parse error: {e}")
        return current_datacontract, False


def _render_editor_panel(agent, current_datacontract: Dict[str, Any]) -> None:
    """Render professional code editor panel with auto-conversion."""
    
    # Professional toolbar with proper alignment
    toolbar_col1, toolbar_col2, toolbar_col3, toolbar_col4 = st.columns([1.5, 1.5, 1.5, 3])
    
    with toolbar_col1:
        format_option = st.selectbox(
            "Format",
            ["yaml", "json"],
            index=0 if st.session_state.ide_format == "yaml" else 1,
            key="format_selector",
            label_visibility="visible"
        )
        
        # AUTO-CONVERT when format changes
        if format_option != st.session_state.ide_format:
            try:
                # Parse current content
                if st.session_state.ide_format == "yaml":
                    data = yaml.safe_load(st.session_state.ide_content)
                else:
                    data = json.loads(st.session_state.ide_content)
                
                # Convert to new format
                if format_option == "json":
                    st.session_state.ide_content = json.dumps(
                        data, indent=2, sort_keys=False
                    )
                else:
                    st.session_state.ide_content = yaml.dump(
                        data, default_flow_style=False, sort_keys=False
                    )
                
                st.session_state.ide_format = format_option
                st.session_state.ide_last_valid_content = st.session_state.ide_content
                st.success(f"Converted to {format_option.upper()}")
                st.rerun()
                
            except Exception as e:
                st.error(f"Conversion failed: {e}")
                st.info("Fix syntax errors before converting formats")
    
    with toolbar_col2:
        if st.button("Sync from Form", use_container_width=True, help="Update editor with form data"):
            st.session_state.ide_content = (
                _datacontract_to_yaml(current_datacontract) 
                if st.session_state.ide_format == "yaml"
                else json.dumps(current_datacontract, indent=2)
            )
            st.rerun()
    
    with toolbar_col3:
        if st.button("Format Code", use_container_width=True, help="Auto-format the code"):
            _format_content()
            st.rerun()
    
    with toolbar_col4:
        # Live validation status with professional styling
        validation_status = _get_validation_status()
        st.markdown(
            f"<div style='padding: 8px 16px; border-radius: 6px; "
            f"background: {validation_status['bg']}; color: {validation_status['color']}; "
            f"text-align: center; font-weight: 500;'>"
            f"{validation_status['icon']} {validation_status['text']}"
            f"</div>",
            unsafe_allow_html=True
        )
    
    st.markdown("<div style='height: 12px;'></div>", unsafe_allow_html=True)
    
    # Code Editor with professional styling
    if ACE_AVAILABLE:
        content = st_ace(
            value=st.session_state.ide_content,
            language=st.session_state.ide_format,
            theme="monokai",
            key="odcs_editor",
            height=500,
            auto_update=True,
            font_size=14,
            tab_size=2,
            wrap=True,
            show_gutter=True,
            show_print_margin=False,
            annotations=_get_validation_annotations(),
            markers=_get_validation_markers()
        )
    else:
        content = st.text_area(
            "DataContract Code",
            value=st.session_state.ide_content,
            height=500,
            key="odcs_editor_fallback",
            label_visibility="collapsed",
            help="Install streamlit-ace for enhanced editor: pip install streamlit-ace"
        )
    
    # Update content if changed
    if content and content != st.session_state.ide_content:
        st.session_state.ide_content = content
        _validate_content_realtime(agent)


def _render_ide_sidebar(agent, current_datacontract: Dict[str, Any]) -> None:
    """Render professional IDE sidebar with clear visual hierarchy."""
    
    # Actions section with professional button grid
    st.markdown("#### Actions")
    
    action_col1, action_col2 = st.columns(2, gap="small")
    
    with action_col1:
        if st.button("💾 Save", use_container_width=True, type="secondary"):
            _save_to_disk()
    
    with action_col2:
        if st.button("Load", use_container_width=True, type="secondary"):
            _show_file_uploader()
    
    action_col3, action_col4 = st.columns(2, gap="small")
    
    with action_col3:
        if st.button("🔍 Validate", use_container_width=True, type="primary"):
            _validate_content_manual(agent)
    
    with action_col4:
        if st.button("🤖 Ask AI", use_container_width=True, type="secondary"):
            _trigger_agent_assistance(agent)
    
    st.divider()
    
    # Validation Results with professional styling
    st.markdown("#### Validation")
    
    if st.session_state.ide_validation_results:
        results = st.session_state.ide_validation_results
        
        if results.get("is_valid"):
            st.success("Contract is valid")
            
            if "completeness_score" in results:
                score = results["completeness_score"]
                st.metric("Completeness", f"{score:.0%}")
        else:
            st.error("Validation errors found")
            
            errors = results.get("errors", [])
            for i, error in enumerate(errors[:3], 1):
                st.markdown(
                    f"**{i}.** `{error.get('field', 'Unknown')}`: "
                    f"{error.get('message', 'Unknown error')}"
                )
            
            if len(errors) > 3:
                st.caption(f"+ {len(errors) - 3} more errors")
            
            if "suggestions" in results and results["suggestions"]:
                st.markdown("**Suggestions:**")
                for suggestion in results["suggestions"][:2]:
                    st.info(suggestion)
    else:
        st.info("Click Validate to check your contract")
    
    st.divider()
    
    # Schema Reference with clean expandable sections
    st.markdown("#### Schema Reference")
    
    with st.expander("📋 ODCS Sections"):
        st.markdown("""
**Required:**
- `metadata` - Contract information
- `scheduling` - Execution schedule
- `technical_ingestion` - Data sources
- `functional_ingestion` - Data processing

**Optional:**
- `anonymization` - Privacy protection
        """)
    
    with st.expander("📄 Example Template"):
        if st.button("Insert Template", use_container_width=True):
            _insert_template()
    
    # Agent Suggestions (if available)
    if "agent_suggestions" in st.session_state and st.session_state.agent_suggestions:
        st.divider()
        st.markdown("#### AI Suggestions")
        
        for i, suggestion in enumerate(st.session_state.agent_suggestions[:3], 1):
            if st.button(
                f"{i}. {suggestion[:40]}...", 
                use_container_width=True,
                key=f"suggestion_{i}"
            ):
                _apply_agent_suggestion(agent, suggestion)


def _get_validation_status() -> Dict[str, str]:
    """Get validation status with professional styling."""
    if not st.session_state.ide_validation_results:
        return {
            "icon": "⏳",
            "text": "Checking...",
            "bg": "#f8f9fa",
            "color": "#6c757d"
        }
    
    if st.session_state.ide_validation_results.get("is_valid"):
        return {
            "icon": "✅",
            "text": "Valid",
            "bg": "#d4edda",
            "color": "#155724"
        }
    
    return {
        "icon": "❌",
        "text": "Invalid",
        "bg": "#f8d7da",
        "color": "#721c24"
    }


def _apply_ide_styles() -> None:
    """Apply professional IDE-specific styles."""
    st.markdown("""
    <style>
    /* IDE Container Styling */
    .stApp [data-testid="column"] {
        padding: 0 !important;
    }
    
    /* Professional Button Styling */
    .stButton > button {
        border-radius: 6px;
        font-weight: 500;
        transition: all 0.2s ease;
        border: 1px solid #dee2e6;
    }
    
    .stButton > button:hover {
        transform: translateY(-1px);
        box-shadow: 0 2px 8px rgba(0,0,0,0.1);
    }
    
    /* Selectbox Styling */
    .stSelectbox > div > div {
        border-radius: 6px;
    }
    
    /* Text Area Styling */
    .stTextArea > div > div > textarea {
        font-family: 'Monaco', 'Menlo', 'Ubuntu Mono', monospace;
        font-size: 14px;
        line-height: 1.5;
        border-radius: 6px;
    }
    
    /* Metric Styling */
    [data-testid="stMetricValue"] {
        font-size: 24px;
        font-weight: 600;
    }
    
    /* Expander Styling */
    .streamlit-expanderHeader {
        border-radius: 6px;
        font-weight: 500;
    }
    
    /* Divider Styling */
    hr {
        margin: 1.5rem 0;
        border-color: #dee2e6;
    }
    
    /* Success/Error Message Styling */
    .stSuccess, .stError, .stInfo, .stWarning {
        border-radius: 6px;
        padding: 12px 16px;
    }
    </style>
    """, unsafe_allow_html=True)


def _datacontract_to_yaml(datacontract: Dict[str, Any]) -> str:
    """Convert datacontract dict to YAML string."""
    if not datacontract:
        return _get_empty_template()
    
    try:
        return yaml.dump(datacontract, default_flow_style=False, sort_keys=False)
    except Exception:
        return _get_empty_template()


def _get_empty_template() -> str:
    """Get empty ODCS template."""
    return """# ODCS DataContract
metadata:
  api_version: "v1"
  kind: "DataContract"
  id: "my-datacontract"
  version: "1.0.0"
  status: "draft"
  owner: "data-team"
  contact: "data-team@company.com"
  description: "Description of your DataContract"

scheduling:
  scheduler: "airflow"
  schedule:
    frequency: "daily"
    time: "02:00"

technical_ingestion:
  source:
    type: "postgresql"
    host: "database.company.com"
    database: "production"
  target:
    type: "s3"
    path: "s3://data-lake/raw/"

functional_ingestion:
  ingestion:
    type: "snapshot"
    mode: "full"
  output:
    format: "parquet"
    path: "s3://data-lake/processed/"
"""


def _format_content() -> None:
    """Auto-format the current content."""
    try:
        if st.session_state.ide_format == "yaml":
            data = yaml.safe_load(st.session_state.ide_content)
            st.session_state.ide_content = yaml.dump(data, default_flow_style=False, sort_keys=False)
        else:
            data = json.loads(st.session_state.ide_content)
            st.session_state.ide_content = json.dumps(data, indent=2, sort_keys=False)
        
        st.success("Content formatted successfully")
        
    except Exception as e:
        st.error(f"Format failed: {e}")


def _validate_content_realtime(agent) -> None:
    """Perform real-time validation of content."""
    try:
        # Parse content
        if st.session_state.ide_format == "yaml":
            data = yaml.safe_load(st.session_state.ide_content)
        else:
            data = json.loads(st.session_state.ide_content)
        
        if not data:
            return
        
        # Validate using agent
        if hasattr(agent, 'validate_section'):
            # Use comprehensive validation
            result = _validate_full_contract(data)
            st.session_state.ide_validation_results = result
        
    except Exception as e:
        st.session_state.ide_validation_results = {
            "is_valid": False,
            "errors": [{"field": "parse", "message": str(e)}]
        }


def _validate_content_manual(agent) -> None:
    """Perform manual validation with detailed feedback."""
    with st.spinner("🔍 Validating DataContract..."):
        _validate_content_realtime(agent)
    
    if st.session_state.ide_validation_results:
        if st.session_state.ide_validation_results.get("is_valid"):
            st.success("✅ Validation completed successfully!")
        else:
            st.error("❌ Validation found issues. Check the sidebar for details.")


def _validate_full_contract(data: Dict[str, Any]) -> Dict[str, Any]:
    """Validate full DataContract using Pydantic validators."""
    try:
        # Use the comprehensive validator
        validator = DataContractValidator(**data)
        result = validator.validate_full()
        
        return {
            "is_valid": result.is_valid,
            "errors": [
                {"field": error.field, "message": error.message}
                for error in result.errors
            ],
            "warnings": result.warnings,
            "completeness_score": _calculate_completeness(data)
        }
        
    except Exception as e:
        return {
            "is_valid": False,
            "errors": [{"field": "validation", "message": str(e)}]
        }


def _calculate_completeness(data: Dict[str, Any]) -> float:
    """Calculate completeness score for DataContract."""
    required_sections = ["metadata", "scheduling", "technical_ingestion", "functional_ingestion"]
    optional_sections = ["anonymization"]
    
    required_score = sum(1 for section in required_sections if section in data and data[section]) / len(required_sections)
    optional_score = sum(1 for section in optional_sections if section in data and data[section]) / len(optional_sections)
    
    return (required_score * 0.8) + (optional_score * 0.2)


def _get_validation_annotations() -> list:
    """Get validation annotations for ACE editor."""
    if not st.session_state.ide_validation_results:
        return []
    
    annotations = []
    results = st.session_state.ide_validation_results
    
    if not results.get("is_valid"):
        for error in results.get("errors", []):
            annotations.append({
                "row": 0,  # Would need line number detection
                "column": 0,
                "text": error.get("message", ""),
                "type": "error"
            })
    
    return annotations


def _get_validation_markers() -> list:
    """Get validation markers for ACE editor."""
    # Could implement line-specific error highlighting
    return []


def _save_to_disk() -> None:
    """Save current content to disk."""
    try:
        filename = f"datacontract_{datetime.now().strftime('%Y%m%d_%H%M%S')}.{st.session_state.ide_format}"
        
        st.download_button(
            label=f"💾 Download {st.session_state.ide_format.upper()}",
            data=st.session_state.ide_content,
            file_name=filename,
            mime="text/yaml" if st.session_state.ide_format == "yaml" else "application/json"
        )
        
    except Exception as e:
        st.error(f"Save failed: {e}")


def _show_file_uploader() -> None:
    """Show file uploader for loading DataContracts."""
    uploaded_file = st.file_uploader(
        "Choose a DataContract file",
        type=["yaml", "yml", "json"],
        key="ide_file_uploader"
    )
    
    if uploaded_file is not None:
        try:
            content = uploaded_file.read().decode("utf-8")
            
            # Detect format
            if uploaded_file.name.endswith(('.yaml', '.yml')):
                st.session_state.ide_format = "yaml"
            else:
                st.session_state.ide_format = "json"
            
            st.session_state.ide_content = content
            st.success(f"✅ Loaded {uploaded_file.name}")
            st.rerun()
            
        except Exception as e:
            st.error(f"Failed to load file: {e}")


def _trigger_agent_assistance(agent) -> None:
    """Trigger agent assistance for current content."""
    try:
        # Parse current content
        if st.session_state.ide_format == "yaml":
            data = yaml.safe_load(st.session_state.ide_content)
        else:
            data = json.loads(st.session_state.ide_content)
        
        # Get agent suggestions
        with st.spinner("🤖 Getting agent suggestions..."):
            suggestions = []
            
            # Analyze each section
            for section in ["metadata", "scheduling", "technical_ingestion", "functional_ingestion"]:
                if section in data:
                    try:
                        analysis = agent._analyze_section_tool(data[section], section)
                        suggestions.extend(analysis.get("recommendations", [])[:2])
                    except:
                        pass
            
            # Add general suggestions
            if not suggestions:
                suggestions = [
                    "Add description to metadata section",
                    "Consider adding anonymization rules",
                    "Validate all required fields are present"
                ]
            
            st.session_state.agent_suggestions = suggestions[:5]  # Limit to 5
        
        st.success("🤖 Agent suggestions updated!")
        
    except Exception as e:
        st.error(f"Agent assistance failed: {e}")


def _insert_template() -> None:
    """Insert a basic template."""
    st.session_state.ide_content = _get_empty_template()
    st.session_state.ide_format = "yaml"
    st.success("📋 Template inserted!")
    st.rerun()


def _apply_agent_suggestion(agent, suggestion: str) -> None:
    """Apply an agent suggestion to the content."""
    # This would implement specific suggestion applications
    # For now, just show the suggestion
    st.info(f"Suggestion: {suggestion}")
    
    # Could implement specific actions like:
    # - Add missing fields
    # - Fix validation errors
    # - Optimize configuration
    pass


# Alternative: Simple code editor without ACE
def render_simple_ide(
    current_datacontract: Dict[str, Any]
) -> Tuple[Dict[str, Any], bool]:
    """
    Render a simple IDE using built-in Streamlit components.
    
    Args:
        current_datacontract: Current DataContract data
        
    Returns:
        Tuple of (updated_datacontract, has_changes)
    """
    st.markdown("### 📝 Simple ODCS Editor")
    
    # Format selection
    format_option = st.radio("Format", ["YAML", "JSON"], horizontal=True)
    
    # Convert to selected format
    if format_option == "YAML":
        content = yaml.dump(current_datacontract, default_flow_style=False)
        language = "yaml"
    else:
        content = json.dumps(current_datacontract, indent=2)
        language = "json"
    
    # Code editor
    edited_content = st.text_area(
        "DataContract Content",
        value=content,
        height=400,
        help="Edit your ODCS DataContract here"
    )
    
    # Action buttons
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("🔍 Validate"):
            try:
                if format_option == "YAML":
                    data = yaml.safe_load(edited_content)
                else:
                    data = json.loads(edited_content)
                
                st.success("✅ Valid format!")
                return data, data != current_datacontract
                
            except Exception as e:
                st.error(f"❌ Parse error: {e}")
                return current_datacontract, False
    
    with col2:
        st.download_button(
            "💾 Download",
            data=edited_content,
            file_name=f"datacontract.{language}",
            mime=f"text/{language}"
        )
    
    with col3:
        if st.button("🔄 Reset"):
            st.rerun()
    
    # Try to parse and return
    try:
        if format_option == "YAML":
            updated_contract = yaml.safe_load(edited_content)
        else:
            updated_contract = json.loads(edited_content)
        
        return updated_contract or {}, updated_contract != current_datacontract
        
    except:
        return current_datacontract, False