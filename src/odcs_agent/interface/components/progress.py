"""
Progress tracking component for ODCS Agent Guide.

Implements progress visualization and state tracking.
"""

from typing import List, Optional

import streamlit as st

from ...models.system_models import ExperienceLevel, ODCSSection


def render_progress_tracker(
    completed_sections: List[str],
    current_section: Optional[str],
    experience_level: ExperienceLevel
) -> None:
    """Render professional progress tracking component."""
    st.markdown("### Progress")
    
    # Calculate overall progress
    all_sections = list(ODCSSection)
    required_sections = _get_required_sections(experience_level)
    
    completed_required = [s for s in completed_sections if s in required_sections]
    total_required = len(required_sections)
    completed_count = len(completed_required)
    
    # Progress bar with professional styling
    if total_required > 0:
        progress = completed_count / total_required
        st.progress(progress)
        st.caption(f"{completed_count} of {total_required} sections completed")
    
    st.markdown("<div style='height: 12px;'></div>", unsafe_allow_html=True)

    for section in all_sections:
        _render_section_progress_item(
            section,
            completed_sections,
            current_section,
            experience_level
        )
    
    # Completion status
    if completed_count == total_required:
        st.success("All required sections completed")
    elif completed_count > 0:
        remaining = total_required - completed_count
        st.info(f"{remaining} section{'s' if remaining != 1 else ''} remaining")


def _render_section_progress_item(
    section: str,
    completed_sections: List[str],
    current_section: Optional[str],
    experience_level: ExperienceLevel
) -> None:
    """Render a single section progress item with professional styling."""
    section_info = _get_section_info(section)
    is_completed = section in completed_sections
    is_current = section == current_section
    is_required = section in _get_required_sections(experience_level)

    # Status icon
    if is_completed:
        icon = "✅"
    elif is_current:
        icon = "▶"
    else:
        icon = "○"

    # Render progress item with clean layout
    col1, col2 = st.columns([0.5, 4.5])

    with col1:
        st.markdown(f"<div style='text-align: center; font-size: 1.2em;'>{icon}</div>", 
                   unsafe_allow_html=True)

    with col2:
        title = section_info["title"]
        if not is_required and experience_level == ExperienceLevel.BEGINNER:
            title += " (Optional)"

        if is_current:
            st.markdown(f"**{title}**")
        elif is_completed:
            st.markdown(f"<span style='text-decoration: line-through; opacity: 0.7;'>{title}</span>", 
                       unsafe_allow_html=True)
        else:
            st.markdown(title)


def _get_section_info(section: str) -> dict:
    """Get display information for a section.
    
    :returns: Dictionary with section display information
    """
    section_info = {
        ODCSSection.METADATA: {
            "title": "Contract Metadata",
            "description": "Basic contract information"
        },
        ODCSSection.SCHEDULING: {
            "title": "Scheduling",
            "description": "Execution timing and dependencies"
        },
        ODCSSection.TECHNICAL_INGESTION: {
            "title": "Technical Ingestion",
            "description": "Data extraction configuration"
        },
        ODCSSection.FUNCTIONAL_INGESTION: {
            "title": "Functional Ingestion",
            "description": "Data transformation and storage"
        },
        ODCSSection.ANONYMIZATION: {
            "title": "Anonymization",
            "description": "Privacy protection rules"
        }
    }
    
    return section_info.get(section, {
        "title": section.replace("_", " ").title(),
        "description": "Section configuration"
    })


def _get_required_sections(experience_level: ExperienceLevel) -> List[str]:
    """
    Get list of required sections based on experience level.
    
    Args:
        experience_level: User's experience level
        
    Returns:
        List of required section identifiers
    """
    # Core required sections for all levels
    required = [
        ODCSSection.METADATA,
        ODCSSection.SCHEDULING,
        ODCSSection.TECHNICAL_INGESTION,
        ODCSSection.FUNCTIONAL_INGESTION
    ]
    
    # Anonymization is optional for all levels
    # Could be made required for certain experience levels or use cases
    
    return required


def render_completion_summary(completed_sections: List[str]) -> None:
    """
    Render a summary of completed sections.

    Args:
        completed_sections: List of completed sections
    """
    if not completed_sections:
        st.info("No sections completed yet. Start with Contract Metadata!")
        return
    
    st.markdown("### ✅ Completed Sections")
    
    for section in completed_sections:
        section_info = _get_section_info(section)
        st.success(f"{section_info['icon']} {section_info['title']}")
    
    # Show next steps
    all_sections = list(ODCSSection)
    remaining = [s for s in all_sections if s not in completed_sections]
    
    if remaining:
        st.markdown("### 📝 Next Steps")
        next_section = remaining[0]
        section_info = _get_section_info(next_section)
        st.info(f"Continue with: {section_info['icon']} {section_info['title']}")
    else:
        st.success("✅ All sections completed! Ready to export your DataContract.")


def render_progress_stats(completed_sections: List[str]) -> None:
    """
    Render progress statistics.
    
    Args:
        completed_sections: List of completed sections
    """
    total_sections = len(ODCSSection)
    completed_count = len(completed_sections)
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Completed", completed_count)
    
    with col2:
        st.metric("Remaining", total_sections - completed_count)
    
    with col3:
        progress_pct = int((completed_count / total_sections) * 100)
        st.metric("Progress", f"{progress_pct}%")