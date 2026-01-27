---
inclusion: fileMatch
fileMatchPattern: "interface/*"
keywords: ["streamlit", "interface", "ui", "progressive"]
---

# Streamlit Interface Patterns for ODCS Agent

## Progressive Complexity Design

### User Experience Levels
```python
class UserLevel(Enum):
    BEGINNER = "beginner"      # Step-by-step guidance, lots of examples
    INTERMEDIATE = "intermediate"  # Balanced guidance and freedom
    ADVANCED = "advanced"      # Minimal guidance, maximum flexibility
```

### Adaptive Interface Components
```python
def render_section_editor(section_name: str, user_level: UserLevel):
    """Render ODCS section editor adapted to user level."""
    if user_level == UserLevel.BEGINNER:
        render_guided_section_editor(section_name)
    elif user_level == UserLevel.INTERMEDIATE:
        render_assisted_section_editor(section_name)
    else:
        render_advanced_section_editor(section_name)
```

## Component Architecture

### Core Components Structure
```
interface/components/
├── navigation.py      # Sidebar navigation and progress tracking
├── welcome.py         # User onboarding and level selection
├── wizard.py          # Step-by-step ODCS creation wizard
├── progress.py        # Progress tracking and validation status
├── editor/            # ODCS section editors
└── validation/        # Real-time validation components
```

### State Management Pattern
```python
class ODCSSessionState:
    """Centralized session state management for ODCS creation."""
    
    @staticmethod
    def initialize():
        """Initialize session state with default values."""
        defaults = {
            'user_level': UserLevel.BEGINNER,
            'current_section': 'datasetDomain',
            'odcs_data': {},
            'validation_errors': {},
            'agent_context': {},
            'progress': 0
        }
        for key, value in defaults.items():
            if key not in st.session_state:
                st.session_state[key] = value
```

## Agent Integration Patterns

### Context-Aware Agent Interaction
```python
def render_agent_chat():
    """Render agent chat interface with context awareness."""
    user_input = st.chat_input("Ask the ODCS agent for help...")
    
    if user_input:
        # Add current ODCS context to agent
        context = {
            'current_section': st.session_state.current_section,
            'odcs_data': st.session_state.odcs_data,
            'user_level': st.session_state.user_level.value,
            'validation_errors': st.session_state.validation_errors
        }
        
        response = run_agent_with_context(user_input, context)
        display_agent_response(response)
```

### Context-Aware Help
```python
def render_contextual_help():
    """Show relevant help based on current section and user level."""
    section = st.session_state.current_section
    level = st.session_state.user_level
    
    with st.expander("� Section Help", expanded=level == UserLevel.BEGINNER):
        help_content = get_section_help(section, level)
        st.markdown(help_content)
```

## Validation Integration

### Real-time Validation Display
```python
def render_validation_status():
    """Display real-time validation status for current ODCS."""
    errors = st.session_state.validation_errors
    
    if not any(errors.values()):
        st.success("✅ All sections valid")
        return
    
    with st.expander("⚠️ Validation Issues", expanded=True):
        for section, section_errors in errors.items():
            if section_errors:
                st.error(f"**{section}**: {len(section_errors)} issues")
                for error in section_errors:
                    st.write(f"• {error}")
```

## Form Generation Patterns

### Dynamic Form Generation
```python
def render_dynamic_section_form(section_name: str, schema: dict):
    """Generate form fields based on ODCS schema definition."""
    section_data = st.session_state.odcs_data.get(section_name, {})
    
    for field_name, field_schema in schema.get('properties', {}).items():
        field_type = field_schema.get('type')
        field_value = section_data.get(field_name)
        
        if field_type == 'string':
            if 'enum' in field_schema:
                new_value = st.selectbox(
                    field_name,
                    options=field_schema['enum'],
                    value=field_value,
                    help=field_schema.get('description')
                )
            else:
                new_value = st.text_input(
                    field_name,
                    value=field_value or '',
                    help=field_schema.get('description')
                )
        
        # Update session state on change
        if new_value != field_value:
            update_field_value(section_name, field_name, new_value)
```

## Performance Optimization

### Efficient Rerenders
```python
# Use st.fragment for isolated updates
@st.fragment
def render_validation_fragment():
    """Isolated validation display that doesn't trigger full rerun."""
    errors = st.session_state.validation_errors
    display_validation_summary(errors)

# Cache expensive operations
@st.cache_data
def load_odcs_schema():
    """Cache ODCS schema definition."""
    return load_schema_from_file()

@st.cache_resource
def initialize_agent():
    """Cache agent initialization."""
    return create_odcs_agent()
```

## Context Engineering Integration

### Token-Efficient Agent Calls
```python
def efficient_agent_query(user_input: str) -> str:
    """Make agent calls with optimized context."""
    # Only include relevant context sections
    relevant_context = {
        'current_section': st.session_state.current_section,
        'recent_changes': get_recent_changes(),  # Last 3 changes only
        'validation_summary': summarize_validation_errors()  # Summary, not full errors
    }
    
    return query_agent_with_context(user_input, relevant_context)
```