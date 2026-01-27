"""
Navigation component for ODCS Agent Guide.

Implements the main navigation structure between ODCS sections.
"""

from typing import List, Optional

import streamlit as st

from ...models.system_models import ExperienceLevel, ODCSSection


def render_navigation(
    current_section: Optional[str],
    completed_sections: List[str],
    experience_level: ExperienceLevel
) -> Optional[str]:
    """Render professional navigation for ODCS sections.
    
    :returns: Selected section or None for dashboard
    """
    st.markdown("### Sections")
    
    # Section definitions with experience-level customization
    sections = _get_sections_for_experience_level(experience_level)
    
    # Dashboard/Overview option
    if st.button(
        "Overview",
        use_container_width=True,
        type="primary" if current_section is None else "secondary",
        key="nav_overview"
    ):
        return None
    
    st.markdown("<div style='height: 8px;'></div>", unsafe_allow_html=True)
    
    selected_section = None
    
    for section_info in sections:
        section = section_info["section"]
        title = section_info["title"]
        description = section_info["description"]
        required = section_info["required"]
        
        # Determine button state
        is_completed = section in completed_sections
        is_current = section == current_section
        is_available = _is_section_available(
            section, completed_sections, experience_level
        )
        
        # Button styling based on state
        if is_current:
            button_type = "primary"
        else:
            button_type = "secondary"
        
        # Create button label with status indicators
        if is_completed:
            status_icon = "✅ "
        elif is_current:
            status_icon = "▶ "
        elif not is_available:
            status_icon = "🔒 "
        else:
            status_icon = ""
        
        button_label = f"{status_icon}{title}"
        
        # Add required indicator for beginners
        if experience_level == ExperienceLevel.BEGINNER and required:
            button_label += " *"
        
        # Render button
        if st.button(
            button_label,
            use_container_width=True,
            type=button_type,
            disabled=not is_available,
            help=description if experience_level != ExperienceLevel.ADVANCED else None,
            key=f"nav_{section}"
        ):
            selected_section = section
        
        # Show description for beginners on current section
        if (experience_level == ExperienceLevel.BEGINNER and is_current):
            st.caption(description)
    
    # Show legend for beginners
    if experience_level == ExperienceLevel.BEGINNER:
        st.markdown("<div style='height: 12px;'></div>", unsafe_allow_html=True)
        st.caption("* Required sections")
    
    return selected_section


def _get_sections_for_experience_level(experience_level: ExperienceLevel) -> List[dict]:
    """Get section definitions customized for experience level.
    
    :returns: List of section definitions
    """
    base_sections = [
        {
            "section": ODCSSection.METADATA,
            "title": "Contract Metadata",
            "description": "Basic information about your DataContract",
            "required": True
        },
        {
            "section": ODCSSection.SCHEDULING,
            "title": "Scheduling",
            "description": "When and how often your data pipeline runs",
            "required": True
        },
        {
            "section": ODCSSection.TECHNICAL_INGESTION,
            "title": "Technical Ingestion",
            "description": "How to extract data from source systems",
            "required": True
        },
        {
            "section": ODCSSection.FUNCTIONAL_INGESTION,
            "title": "Functional Ingestion",
            "description": "How to transform and store your data",
            "required": True
        },
        {
            "section": ODCSSection.ANONYMIZATION,
            "title": "Anonymization",
            "description": "Privacy protection for sensitive data",
            "required": False
        }
    ]
    
    # Customize based on experience level
    if experience_level == ExperienceLevel.BEGINNER:
        for section in base_sections:
            if section["section"] == ODCSSection.TECHNICAL_INGESTION:
                section["title"] = "Data Sources"
                section["description"] = "Where your data comes from"
            elif section["section"] == ODCSSection.FUNCTIONAL_INGESTION:
                section["title"] = "Data Processing"
                section["description"] = "How to process and store your data"
    
    return base_sections


def _is_section_available(
    section: str, 
    completed_sections: List[str], 
    experience_level: ExperienceLevel
) -> bool:
    """
    Check if a section is available for editing.
    
    Args:
        section: Section to check
        completed_sections: List of completed sections
        experience_level: User's experience level
        
    Returns:
        True if section is available, False otherwise
    """
    # Advanced users can access any section
    if experience_level == ExperienceLevel.ADVANCED:
        return True
    
    # For beginners and intermediate, enforce some order
    section_order = [
        ODCSSection.METADATA,
        ODCSSection.SCHEDULING,
        ODCSSection.TECHNICAL_INGESTION,
        ODCSSection.FUNCTIONAL_INGESTION,
        ODCSSection.ANONYMIZATION
    ]
    
    try:
        section_index = section_order.index(section)
    except ValueError:
        return True  # Unknown section, allow access
    
    # For beginners, enforce strict order
    if experience_level == ExperienceLevel.BEGINNER:
        # Must complete previous sections first
        for i in range(section_index):
            if section_order[i] not in completed_sections:
                return False
        return True
    
    # For intermediate, allow some flexibility
    # Must have at least completed metadata to access other sections
    if section == ODCSSection.METADATA:
        return True
    
    return ODCSSection.METADATA in completed_sections


def render_section_breadcrumb(current_section: Optional[str]) -> None:
    """
    Render breadcrumb navigation for current section.
    
    Args:
        current_section: Currently active section
    """
    if not current_section:
        st.markdown("🏠 **Overview**")
        return
    
    section_titles = {
        ODCSSection.METADATA: "Contract Metadata",
        ODCSSection.SCHEDULING: "Scheduling Configuration", 
        ODCSSection.TECHNICAL_INGESTION: "Technical Ingestion",
        ODCSSection.FUNCTIONAL_INGESTION: "Functional Ingestion",
        ODCSSection.ANONYMIZATION: "Anonymization Configuration"
    }
    
    title = section_titles.get(current_section, current_section.replace("_", " ").title())
    st.markdown(f"🏠 Overview > **{title}**")