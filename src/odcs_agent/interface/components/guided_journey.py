"""Guided user journey component with next steps and contextual help."""

import streamlit as st
from typing import Optional, List
from ...models.system_models import ODCSSection, ExperienceLevel


def render_next_steps() -> None:
    """Render next steps guidance."""
    current = st.session_state.get("current_section")
    completed = st.session_state.get("completed_sections", [])
    experience = st.session_state.get("experience_level")

    st.markdown("""
    <style>
    .next-steps-card {
        background: linear-gradient(135deg, #e3f2fd 0%, #bbdefb 100%);
        padding: 1.25rem;
        border-radius: 10px;
        border-left: 4px solid #1976d2;
        margin: 1rem 0;
    }
    .next-steps-title {
        font-size: 1.1rem;
        font-weight: 600;
        color: #1565c0;
        margin-bottom: 0.5rem;
    }
    .next-steps-content {
        color: #424242;
        line-height: 1.6;
    }
    </style>
    """, unsafe_allow_html=True)

    # Determine next step
    next_step = _determine_next_step(current, completed, experience)

    if next_step:
        st.markdown(
            f"<div class='next-steps-card'>"
            f"<div class='next-steps-title'>{next_step['icon']} Next Step</div>"
            f"<div class='next-steps-content'>{next_step['message']}</div>"
            f"</div>",
            unsafe_allow_html=True
        )

        if next_step.get("action"):
            if st.button(
                next_step["action"]["label"],
                type="primary",
                use_container_width=True
            ):
                next_step["action"]["callback"]()


def _determine_next_step(
    current: Optional[str],
    completed: List[str],
    experience: Optional[ExperienceLevel]
) -> Optional[dict]:
    """Determine next logical step for user."""
    # No current section - start with metadata
    if not current:
        return {
            "icon": "🚀",
            "message": "Start by defining your contract metadata",
            "action": {
                "label": "Go to Contract Metadata →",
                "callback": lambda: _navigate_to_section(ODCSSection.METADATA)
            }
        }

    # Current section not completed
    if current not in completed:
        section_name = current.replace("_", " ").title()
        return {
            "icon": "✏️",
            "message": f"Complete the {section_name} section to continue",
            "action": None
        }

    # Current section completed - suggest next
    next_section = _get_next_section(completed)

    if next_section:
        section_name = next_section.replace("_", " ").title()
        return {
            "icon": "✅",
            "message": f"Great! {current.replace('_', ' ').title()} is complete. "
                      f"Continue with {section_name}",
            "action": {
                "label": f"Go to {section_name} →",
                "callback": lambda: _navigate_to_section(next_section)
            }
        }

    # All sections completed
    return {
        "icon": "🎉",
        "message": "All sections complete! Your DataContract is ready to export",
        "action": {
            "label": "Export Contract →",
            "callback": _show_export_options
        }
    }


def _get_next_section(completed: List[str]) -> Optional[str]:
    """Get next section to work on."""
    all_sections = [
        ODCSSection.METADATA,
        ODCSSection.SCHEDULING,
        ODCSSection.TECHNICAL_INGESTION,
        ODCSSection.FUNCTIONAL_INGESTION,
        ODCSSection.ANONYMIZATION
    ]

    for section in all_sections:
        if section not in completed:
            return section

    return None


def _navigate_to_section(section: str) -> None:
    """Navigate to specified section."""
    st.session_state.current_section = section
    st.rerun()


def _show_export_options() -> None:
    """Show export options."""
    st.session_state.show_export_dialog = True
    st.rerun()


def render_progress_milestones() -> None:
    """Render progress milestones."""
    completed = st.session_state.get("completed_sections", [])
    total = 5
    progress = len(completed) / total

    milestones = [
        {"threshold": 0.2, "icon": "🌱", "title": "Getting Started",
         "message": "First section completed!"},
        {"threshold": 0.5, "icon": "🌿", "title": "Halfway There",
         "message": "You're making great progress!"},
        {"threshold": 0.8, "icon": "🌳", "title": "Almost Done",
         "message": "Just a few more sections!"},
        {"threshold": 1.0, "icon": "🎉", "title": "Complete",
         "message": "All sections finished!"}
    ]

    # Find current milestone
    current_milestone = None
    for milestone in milestones:
        if progress >= milestone["threshold"]:
            current_milestone = milestone

    if current_milestone and progress == current_milestone["threshold"]:
        st.success(
            f"{current_milestone['icon']} **{current_milestone['title']}** - "
            f"{current_milestone['message']}"
        )


def render_contextual_help() -> None:
    """Render contextual help based on current section."""
    current = st.session_state.get("current_section")

    if not current:
        return

    help_content = _get_section_help(current)

    if help_content:
        with st.expander("💡 Help & Tips", expanded=False):
            st.markdown(help_content)


def _get_section_help(section: str) -> Optional[str]:
    """Get help content for section."""
    help_map = {
        ODCSSection.METADATA: """
**Contract Metadata** defines basic information about your DataContract:

- **Contract ID**: Unique identifier (e.g., `customer-data-contract`)
- **Version**: Semantic version (e.g., `1.0.0`)
- **Owner**: Team responsible for this contract
- **Contact**: Email for support
- **Description**: Clear explanation of the contract's purpose

**Tips:**
- Use lowercase with hyphens for IDs
- Follow semantic versioning (MAJOR.MINOR.PATCH)
- Include comprehensive descriptions
        """,

        ODCSSection.SCHEDULING: """
**Scheduling Configuration** defines when your data pipeline runs:

- **Scheduler**: Orchestration tool (e.g., Airflow, Dagster)
- **Frequency**: How often to run (daily, hourly, etc.)
- **Time**: Specific execution time
- **Dependencies**: Other jobs that must complete first

**Tips:**
- Consider data freshness requirements
- Account for source system availability
- Plan for timezone differences
        """,

        ODCSSection.TECHNICAL_INGESTION: """
**Technical Ingestion** defines how to extract data:

- **Source Type**: Database, API, file, etc.
- **Connection**: Host, database, credentials
- **Target**: Where to store raw data
- **Format**: Data format (Parquet, JSON, etc.)

**Tips:**
- Use connection pooling for databases
- Implement retry logic for APIs
- Consider incremental extraction
        """,

        ODCSSection.FUNCTIONAL_INGESTION: """
**Functional Ingestion** defines data transformation:

- **Ingestion Type**: Snapshot, accumulation, or consolidation
- **Mode**: Full or incremental
- **Transformations**: Data cleaning and enrichment
- **Output**: Final data destination

**Tips:**
- Choose snapshot for point-in-time data
- Use incremental for large datasets
- Document transformation logic
        """,

        ODCSSection.ANONYMIZATION: """
**Anonymization** protects sensitive data:

- **Methods**: Hashing, masking, tokenization
- **Fields**: Which fields to anonymize
- **Reversibility**: Can data be de-anonymized?
- **Compliance**: GDPR, CCPA requirements

**Tips:**
- Identify PII early
- Use strong hashing algorithms
- Test anonymization thoroughly
        """
    }

    return help_map.get(section)


def render_inline_validation_feedback() -> None:
    """Render inline validation feedback."""
    validation_errors = st.session_state.get("validation_errors", [])

    if validation_errors:
        st.error(f"⚠️ {len(validation_errors)} validation errors found")

        with st.expander("View Errors", expanded=True):
            for i, error in enumerate(validation_errors[:5], 1):
                st.markdown(
                    f"**{i}.** `{error.get('field')}`: {error.get('message')}"
                )

            if len(validation_errors) > 5:
                st.caption(f"+ {len(validation_errors) - 5} more errors")

        # Offer AI help
        if st.button("🤖 Ask AI to Help Fix Errors"):
            st.session_state.chat_input_prefill = (
                "Help me fix these validation errors"
            )
            st.rerun()
