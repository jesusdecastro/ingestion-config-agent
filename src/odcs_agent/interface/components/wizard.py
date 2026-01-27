"""
Section wizard component for ODCS Agent Guide.

Implements step-by-step guidance for each ODCS section with real-time
Pydantic validation and agent-powered assistance.
"""

from typing import Dict, Any, Optional, List
import streamlit as st

from ...models.system_models import ExperienceLevel, ODCSSection
from ...models.validators import (
    ContractMetadataValidator,
    SchedulingValidator, 
    TechnicalIngestionValidator,
    FunctionalIngestionValidator
)


def render_section_wizard(
    section: str,
    experience_level: ExperienceLevel,
    current_data: Dict[str, Any]
) -> Optional[Dict[str, Any]]:
    """
    Render the section wizard with step-by-step guidance.
    
    Args:
        section: ODCS section to render
        experience_level: User's experience level
        current_data: Current section data
        
    Returns:
        Updated section data or None if no changes
    """
    # Get wizard configuration for this section
    wizard_config = _get_wizard_config(section, experience_level)
    
    if not wizard_config:
        st.error(f"No wizard configuration found for section: {section}")
        return current_data
    
    # Render section header
    _render_section_header(wizard_config, experience_level)
    
    # Initialize section data if empty
    if not current_data:
        current_data = {}
    
    # Render wizard steps
    updated_data = _render_wizard_steps(
        wizard_config["steps"],
        current_data,
        experience_level
    )
    
    # Render section footer with actions
    _render_section_footer(section, updated_data, experience_level)
    
    return updated_data


def _get_wizard_config(section: str, experience_level: ExperienceLevel) -> Optional[Dict[str, Any]]:
    """
    Get wizard configuration for a specific section and experience level.
    
    Args:
        section: ODCS section
        experience_level: User's experience level
        
    Returns:
        Wizard configuration dictionary
    """
    configs = {
        ODCSSection.METADATA: {
            "title": "Contract Metadata",
            "icon": "📋",
            "description": "Define basic information about your DataContract",
            "steps": [
                {
                    "title": "Basic Information",
                    "fields": [
                        {
                            "key": "id",
                            "label": "Contract ID",
                            "type": "text",
                            "required": True,
                            "help": "Unique identifier for this DataContract (e.g., customer-data-v1)",
                            "placeholder": "my-datacontract-v1"
                        },
                        {
                            "key": "version",
                            "label": "Version",
                            "type": "text",
                            "required": True,
                            "help": "Semantic version of this contract (e.g., 1.0.0)",
                            "placeholder": "1.0.0"
                        },
                        {
                            "key": "api_version",
                            "label": "API Version",
                            "type": "selectbox",
                            "required": True,
                            "options": ["v1", "v2", "v3"],
                            "default": "v1",
                            "help": "ODCS API version to use"
                        },
                        {
                            "key": "kind",
                            "label": "Contract Kind",
                            "type": "selectbox",
                            "required": True,
                            "options": ["DataContract"],
                            "default": "DataContract",
                            "help": "Type of contract (always DataContract for ODCS)"
                        }
                    ]
                },
                {
                    "title": "Ownership & Contact",
                    "fields": [
                        {
                            "key": "owner",
                            "label": "Owner Team",
                            "type": "text",
                            "required": True,
                            "help": "Team responsible for this DataContract",
                            "placeholder": "data-engineering-team"
                        },
                        {
                            "key": "contact",
                            "label": "Contact Email",
                            "type": "text",
                            "required": True,
                            "help": "Email for support and questions",
                            "placeholder": "data-team@company.com"
                        },
                        {
                            "key": "description",
                            "label": "Description",
                            "type": "textarea",
                            "required": False,
                            "help": "What this DataContract is for and what data it processes",
                            "placeholder": "This contract defines the processing of customer data..."
                        }
                    ]
                },
                {
                    "title": "Classification & Status",
                    "fields": [
                        {
                            "key": "status",
                            "label": "Status",
                            "type": "selectbox",
                            "required": True,
                            "options": ["active", "deprecated", "draft"],
                            "default": "draft",
                            "help": "Current status of this contract"
                        },
                        {
                            "key": "tags",
                            "label": "Tags",
                            "type": "multiselect",
                            "required": False,
                            "options": ["customer-data", "pii", "financial", "analytics", "real-time", "batch"],
                            "help": "Classification tags for this contract"
                        }
                    ]
                }
            ]
        },
        ODCSSection.SCHEDULING: {
            "title": "Scheduling Configuration",
            "icon": "⏰",
            "description": "Define when and how your data pipeline runs",
            "steps": [
                {
                    "title": "Scheduler Settings",
                    "fields": [
                        {
                            "key": "scheduler",
                            "label": "Scheduler Type",
                            "type": "selectbox",
                            "required": True,
                            "options": ["airflow", "databricks", "aws-glue", "cron"],
                            "help": "Orchestration tool used to run this pipeline"
                        },
                        {
                            "key": "schedule_frequency",
                            "label": "Frequency",
                            "type": "selectbox",
                            "required": True,
                            "options": ["daily", "hourly", "weekly", "monthly", "custom"],
                            "help": "How often the pipeline should run"
                        },
                        {
                            "key": "schedule_time",
                            "label": "Schedule Time",
                            "type": "time",
                            "required": False,
                            "help": "Specific time to run (for daily/weekly schedules)"
                        }
                    ]
                },
                {
                    "title": "Execution Settings",
                    "fields": [
                        {
                            "key": "timeout",
                            "label": "Timeout (minutes)",
                            "type": "number",
                            "required": False,
                            "min_value": 1,
                            "max_value": 1440,
                            "help": "Maximum execution time before timeout"
                        },
                        {
                            "key": "retry_count",
                            "label": "Retry Count",
                            "type": "number",
                            "required": False,
                            "min_value": 0,
                            "max_value": 10,
                            "default": 3,
                            "help": "Number of retries on failure"
                        }
                    ]
                }
            ]
        },
        ODCSSection.TECHNICAL_INGESTION: {
            "title": "Technical Ingestion" if experience_level == ExperienceLevel.ADVANCED else "Data Sources",
            "icon": "🔌",
            "description": "Configure how to extract data from source systems",
            "steps": [
                {
                    "title": "Source Configuration",
                    "fields": [
                        {
                            "key": "source_type",
                            "label": "Source Type",
                            "type": "selectbox",
                            "required": True,
                            "options": ["sql-server", "postgresql", "mysql", "oracle", "api", "file"],
                            "help": "Type of data source"
                        },
                        {
                            "key": "source_host",
                            "label": "Host/Endpoint",
                            "type": "text",
                            "required": True,
                            "help": "Database host or API endpoint",
                            "placeholder": "database.company.com"
                        },
                        {
                            "key": "source_database",
                            "label": "Database/Schema",
                            "type": "text",
                            "required": False,
                            "help": "Database or schema name",
                            "placeholder": "production_db"
                        }
                    ]
                },
                {
                    "title": "Target Configuration",
                    "fields": [
                        {
                            "key": "target_type",
                            "label": "Target Type",
                            "type": "selectbox",
                            "required": True,
                            "options": ["s3", "azure-data-lake", "databricks", "local"],
                            "help": "Where to store extracted data"
                        },
                        {
                            "key": "target_path",
                            "label": "Target Path",
                            "type": "text",
                            "required": True,
                            "help": "Storage path or bucket",
                            "placeholder": "s3://my-bucket/raw-data/"
                        }
                    ]
                }
            ]
        },
        ODCSSection.FUNCTIONAL_INGESTION: {
            "title": "Functional Ingestion" if experience_level == ExperienceLevel.ADVANCED else "Data Processing",
            "icon": "⚙️",
            "description": "Configure how to transform and store your data",
            "steps": [
                {
                    "title": "Processing Configuration",
                    "fields": [
                        {
                            "key": "ingestion_type",
                            "label": "Ingestion Type",
                            "type": "selectbox",
                            "required": True,
                            "options": ["snapshot", "accumulation", "consolidation"],
                            "help": "How data should be processed and stored"
                        },
                        {
                            "key": "ingestion_mode",
                            "label": "Ingestion Mode",
                            "type": "selectbox",
                            "required": True,
                            "options": ["full", "incremental"],
                            "help": "Full reload or incremental updates"
                        }
                    ]
                },
                {
                    "title": "Output Configuration",
                    "fields": [
                        {
                            "key": "output_format",
                            "label": "Output Format",
                            "type": "selectbox",
                            "required": True,
                            "options": ["parquet", "delta", "json", "csv"],
                            "help": "Format for processed data"
                        },
                        {
                            "key": "output_path",
                            "label": "Output Path",
                            "type": "text",
                            "required": True,
                            "help": "Where to store processed data",
                            "placeholder": "s3://my-bucket/processed-data/"
                        }
                    ]
                }
            ]
        },
        ODCSSection.ANONYMIZATION: {
            "title": "Anonymization Configuration",
            "icon": "🔒",
            "description": "Configure privacy protection for sensitive data",
            "steps": [
                {
                    "title": "Anonymization Methods",
                    "fields": [
                        {
                            "key": "enable_anonymization",
                            "label": "Enable Anonymization",
                            "type": "checkbox",
                            "required": False,
                            "default": False,
                            "help": "Enable privacy protection for sensitive fields"
                        },
                        {
                            "key": "default_method",
                            "label": "Default Method",
                            "type": "selectbox",
                            "required": False,
                            "options": ["hashing", "masking", "encryption"],
                            "help": "Default anonymization method"
                        }
                    ]
                }
            ]
        }
    }
    
    return configs.get(section)


def _render_section_header(wizard_config: Dict[str, Any], experience_level: ExperienceLevel) -> None:
    """
    Render the section header with title and description.
    
    Args:
        wizard_config: Wizard configuration
        experience_level: User's experience level
    """
    st.title(f"{wizard_config['icon']} {wizard_config['title']}")
    
    if experience_level == ExperienceLevel.BEGINNER:
        st.info(f"ℹ️ {wizard_config['description']}")
    
    st.markdown("---")


def _render_wizard_steps(
    steps: List[Dict[str, Any]],
    current_data: Dict[str, Any],
    experience_level: ExperienceLevel
) -> Dict[str, Any]:
    """
    Render wizard steps with form fields.
    
    Args:
        steps: List of wizard steps
        current_data: Current section data
        experience_level: User's experience level
        
    Returns:
        Updated section data
    """
    updated_data = current_data.copy()
    
    # For beginners, show steps as tabs
    if experience_level == ExperienceLevel.BEGINNER and len(steps) > 1:
        step_names = [step["title"] for step in steps]
        selected_tab = st.tabs(step_names)
        
        for i, step in enumerate(steps):
            with selected_tab[i]:
                _render_step_fields(step["fields"], updated_data)
    else:
        # For intermediate/advanced, show all fields in sections
        for step in steps:
            st.subheader(step["title"])
            _render_step_fields(step["fields"], updated_data)
            st.markdown("---")
    
    return updated_data


def _render_step_fields(fields: List[Dict[str, Any]], data: Dict[str, Any]) -> None:
    """
    Render form fields for a wizard step.
    
    Args:
        fields: List of field configurations
        data: Data dictionary to update
    """
    for field in fields:
        field_key = field["key"]
        field_type = field["type"]
        label = field["label"]
        required = field.get("required", False)
        help_text = field.get("help", "")
        
        # Add required indicator
        if required:
            label += " *"
        
        # Get current value
        current_value = data.get(field_key, field.get("default"))
        
        # Render field based on type
        if field_type == "text":
            value = st.text_input(
                label,
                value=current_value or "",
                placeholder=field.get("placeholder", ""),
                help=help_text
            )
            if value:
                data[field_key] = value
        
        elif field_type == "textarea":
            value = st.text_area(
                label,
                value=current_value or "",
                placeholder=field.get("placeholder", ""),
                help=help_text
            )
            if value:
                data[field_key] = value
        
        elif field_type == "selectbox":
            options = field.get("options", [])
            index = 0
            if current_value and current_value in options:
                index = options.index(current_value)
            
            value = st.selectbox(
                label,
                options=options,
                index=index,
                help=help_text
            )
            data[field_key] = value
        
        elif field_type == "multiselect":
            options = field.get("options", [])
            default_values = current_value if isinstance(current_value, list) else []
            
            values = st.multiselect(
                label,
                options=options,
                default=default_values,
                help=help_text
            )
            if values:
                data[field_key] = values
        
        elif field_type == "number":
            min_val = field.get("min_value", 0)
            max_val = field.get("max_value", 100)
            
            value = st.number_input(
                label,
                min_value=min_val,
                max_value=max_val,
                value=current_value or field.get("default", min_val),
                help=help_text
            )
            data[field_key] = value
        
        elif field_type == "checkbox":
            value = st.checkbox(
                label,
                value=current_value or field.get("default", False),
                help=help_text
            )
            data[field_key] = value
        
        elif field_type == "time":
            import datetime
            default_time = datetime.time(9, 0)  # 9:00 AM default
            if current_value:
                try:
                    default_time = datetime.time.fromisoformat(current_value)
                except ValueError:
                    pass
            
            value = st.time_input(
                label,
                value=default_time,
                help=help_text
            )
            data[field_key] = value.isoformat()


def _render_section_footer(
    section: str,
    data: Dict[str, Any],
    experience_level: ExperienceLevel
) -> None:
    """
    Render section footer with real-time Pydantic validation and actions.
    
    Args:
        section: Current section
        data: Section data
        experience_level: User's experience level
    """
    st.markdown("---")
    
    # Real-time validation using Pydantic
    validation_result = _validate_section_data(section, data)
    
    col1, col2, col3 = st.columns([2, 1, 1])
    
    with col1:
        # Show validation status with detailed feedback
        if validation_result["is_valid"]:
            st.success("✅ Section is complete and valid")
            
            # Get agent for additional analysis if available
            if "agent" in st.session_state:
                try:
                    agent = st.session_state.agent
                    analysis = agent._analyze_section_tool(data, section)
                    
                    completeness_score = analysis.get("completeness_score", 0)
                    if completeness_score < 1.0:
                        st.info(f"📊 Completeness: {completeness_score:.0%} - Consider adding optional fields")
                    
                    # Show recommendations if any
                    recommendations = analysis.get("recommendations", [])
                    if recommendations and experience_level != ExperienceLevel.BEGINNER:
                        with st.expander("💡 Suggestions for improvement"):
                            for rec in recommendations[:3]:  # Show top 3
                                st.markdown(f"• {rec}")
                                
                except Exception as e:
                    # Silently handle agent errors
                    pass
        else:
            st.error(f"❌ {len(validation_result['errors'])} validation error(s)")
            
            # Show detailed errors
            if experience_level == ExperienceLevel.BEGINNER or st.button("Show Details"):
                for error in validation_result["errors"]:
                    st.error(f"**{error['field']}**: {error['message']}")
                    
                    # Provide helpful suggestions for common errors
                    field = error['field']
                    if 'email' in field.lower() or 'contact' in field.lower():
                        st.info("💡 Use format: user@company.com")
                    elif 'version' in field.lower():
                        st.info("💡 Use semantic versioning: 1.0.0")
                    elif 'id' in field.lower():
                        st.info("💡 Use kebab-case: my-contract-v1")
    
    with col2:
        if st.button("💾 Save Section", use_container_width=True):
            # Update session state
            if "datacontract" not in st.session_state:
                st.session_state.datacontract = {}
            
            st.session_state.datacontract[section] = data
            
            # Mark as completed if valid
            if validation_result["is_valid"]:
                if "completed_sections" not in st.session_state:
                    st.session_state.completed_sections = []
                
                if section not in st.session_state.completed_sections:
                    st.session_state.completed_sections.append(section)
            
            st.success("Section saved!")
    
    with col3:
        if st.button("🔄 Reset Section", use_container_width=True):
            if st.session_state.get(f"confirm_reset_{section}", False):
                # Clear the section data
                if "datacontract" in st.session_state and section in st.session_state.datacontract:
                    del st.session_state.datacontract[section]
                
                # Remove from completed sections
                if "completed_sections" in st.session_state and section in st.session_state.completed_sections:
                    st.session_state.completed_sections.remove(section)
                
                st.session_state[f"confirm_reset_{section}"] = False
                st.rerun()
            else:
                st.session_state[f"confirm_reset_{section}"] = True
                st.warning("Click again to confirm reset")


def _validate_section_data(section: str, data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Validate section data using Pydantic validators and return validation results.
    
    Args:
        section: Section to validate
        data: Section data
        
    Returns:
        Validation result dictionary
    """
    errors = []
    
    try:
        # Use appropriate Pydantic validator for each section
        if section == ODCSSection.METADATA:
            # Convert UI data to validator format
            validator_data = {
                "api_version": data.get("api_version", "v1"),
                "kind": data.get("kind", "DataContract"),
                "id": data.get("id", ""),
                "version": data.get("version", ""),
                "status": data.get("status", "draft"),
                "owner": data.get("owner", ""),
                "contact": data.get("contact", ""),
                "description": data.get("description", ""),
                "tags": data.get("tags", [])
            }
            
            # Validate using Pydantic
            ContractMetadataValidator(**validator_data)
            
        elif section == ODCSSection.SCHEDULING:
            # Convert UI data to validator format
            validator_data = {
                "scheduler": data.get("scheduler", ""),
                "schedule": {
                    "frequency": data.get("schedule_frequency", ""),
                    "time": data.get("schedule_time", ""),
                },
                "timeout": data.get("timeout"),
                "retry_count": data.get("retry_count", 3)
            }
            
            # Remove None values
            validator_data = {k: v for k, v in validator_data.items() if v is not None}
            if validator_data["schedule"]:
                validator_data["schedule"] = {k: v for k, v in validator_data["schedule"].items() if v}
            
            SchedulingValidator(**validator_data)
            
        elif section == ODCSSection.TECHNICAL_INGESTION:
            # Convert UI data to validator format
            validator_data = {
                "source": {
                    "type": data.get("source_type", ""),
                    "host": data.get("source_host", ""),
                    "database": data.get("source_database", "")
                },
                "target": {
                    "type": data.get("target_type", ""),
                    "path": data.get("target_path", "")
                }
            }
            
            # Remove empty values
            if validator_data["source"]:
                validator_data["source"] = {k: v for k, v in validator_data["source"].items() if v}
            if validator_data["target"]:
                validator_data["target"] = {k: v for k, v in validator_data["target"].items() if v}
            
            TechnicalIngestionValidator(**validator_data)
            
        elif section == ODCSSection.FUNCTIONAL_INGESTION:
            # Convert UI data to validator format
            validator_data = {
                "ingestion": {
                    "type": data.get("ingestion_type", ""),
                    "mode": data.get("ingestion_mode", "")
                },
                "output": {
                    "format": data.get("output_format", ""),
                    "path": data.get("output_path", "")
                }
            }
            
            # Remove empty values
            if validator_data["ingestion"]:
                validator_data["ingestion"] = {k: v for k, v in validator_data["ingestion"].items() if v}
            if validator_data["output"]:
                validator_data["output"] = {k: v for k, v in validator_data["output"].items() if v}
            
            FunctionalIngestionValidator(**validator_data)
            
    except Exception as e:
        # Parse Pydantic validation errors
        if hasattr(e, 'errors'):
            for error in e.errors():
                field_path = " -> ".join(str(loc) for loc in error['loc'])
                errors.append({
                    "field": field_path,
                    "message": error['msg']
                })
        else:
            errors.append({
                "field": "general",
                "message": str(e)
            })
    
    return {
        "is_valid": len(errors) == 0,
        "errors": errors
    }