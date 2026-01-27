# Design Document: Streamlit Interface

## Introduction

This document outlines the design for the Streamlit Interface component of the ODCS Agent system. The interface provides an intuitive, progressive web application for creating ODCS DataContracts with adaptive complexity based on user experience levels.

## Architecture Overview

### Component Structure

```
src/odcs_agent/interface/
├── streamlit_app.py          # Main application orchestrator
├── state_manager.py          # Session and persistence management
└── components/
    ├── welcome.py            # Experience level selection
    ├── navigation.py         # Section navigation and progress
    ├── wizard.py             # Step-by-step form generation
    └── progress.py           # Progress tracking and indicators
```

### Design Principles

1. **Progressive Complexity**: Interface adapts to user experience level (Beginner, Intermediate, Advanced)
2. **Responsive Design**: Mobile-first approach with adaptive layouts
3. **State Persistence**: Automatic saving and restoration of user progress
4. **Real-time Validation**: Immediate feedback with contextual error messages
5. **Guided Workflow**: Step-by-step wizards with contextual help

## Core Components

### 1. Main Application (ODCSStreamlitApp)

**Responsibilities:**
- Application lifecycle management
- Session state initialization
- Responsive layout orchestration
- Custom CSS injection for styling

**Key Features:**
- Automatic state persistence
- Mobile-responsive design
- Experience level adaptation
- Navigation flow control

### 2. State Manager

**Responsibilities:**
- Session state persistence to local storage
- DataContract import/export functionality
- Backup and restore capabilities
- Cross-session state recovery

**Data Model:**
```python
{
    "timestamp": "ISO datetime",
    "experience_level": "beginner|intermediate|advanced",
    "current_section": "metadata|scheduling|...",
    "datacontract": {
        "metadata": {...},
        "scheduling": {...},
        # ... other sections
    },
    "completed_sections": ["metadata", "scheduling"],
    "show_welcome": boolean,
    "navigation_history": [...]
}
```

### 3. Navigation Component

**Responsibilities:**
- Section-based navigation with progress indicators
- Experience-level appropriate section ordering
- Availability control based on dependencies
- Visual progress tracking

**Navigation Rules:**
- **Beginner**: Enforced sequential completion (metadata → scheduling → technical → functional → anonymization)
- **Intermediate**: Flexible navigation with metadata prerequisite
- **Advanced**: Full access to all sections

### 4. Wizard Component

**Responsibilities:**
- Dynamic form generation based on section configuration
- Step-by-step guidance with contextual help
- Real-time validation and feedback
- Experience-level appropriate field presentation

**Form Generation Strategy:**
- Configuration-driven field rendering
- Adaptive complexity based on experience level
- Contextual help and tooltips
- Auto-suggestions and validation

## User Experience Design

### Experience Levels

#### Beginner Mode
- **Interface**: Simplified terminology, extensive tooltips
- **Navigation**: Sequential, guided workflow
- **Forms**: Tabbed steps with explanations
- **Help**: Inline educational content, examples
- **Validation**: Detailed error messages with suggestions

#### Intermediate Mode
- **Interface**: Standard terminology, contextual help
- **Navigation**: Flexible with basic prerequisites
- **Forms**: Sectioned forms with optional guidance
- **Help**: Contextual tooltips and help panels
- **Validation**: Clear error messages with hints

#### Advanced Mode
- **Interface**: Technical terminology, minimal guidance
- **Navigation**: Full access to all sections
- **Forms**: Compact, efficient layouts
- **Help**: Minimal, on-demand help
- **Validation**: Concise error reporting

### Responsive Design Strategy

#### Desktop (>1200px)
- Three-column layout: Sidebar navigation, main content, help panel
- Full wizard steps visible
- Expanded form fields with inline validation

#### Tablet (768px-1200px)
- Two-column layout: Collapsible sidebar, main content
- Condensed wizard steps
- Stacked form elements

#### Mobile (<768px)
- Single-column layout with hamburger navigation
- Simplified wizard with step indicators
- Touch-optimized form controls

## Data Flow Architecture

### Form Data Management

```mermaid
graph TD
    A[User Input] --> B[Wizard Component]
    B --> C[Real-time Validation]
    C --> D[Session State Update]
    D --> E[State Manager]
    E --> F[Local Persistence]
    
    G[Page Load] --> H[State Manager]
    H --> I[Session State Restoration]
    I --> J[Form Population]
```

### Validation Pipeline

1. **Field-level Validation**: Immediate feedback on input
2. **Section-level Validation**: Completeness and consistency checks
3. **Cross-section Validation**: Dependency and integration validation
4. **Export Validation**: Final ODCS compliance verification

## Section Configuration System

### Wizard Configuration Schema

```python
{
    "title": "Section Display Name",
    "icon": "📋",
    "description": "Section purpose and scope",
    "steps": [
        {
            "title": "Step Name",
            "fields": [
                {
                    "key": "field_name",
                    "label": "Display Label",
                    "type": "text|selectbox|multiselect|number|checkbox|textarea|time",
                    "required": boolean,
                    "help": "Contextual help text",
                    "placeholder": "Example input",
                    "options": ["option1", "option2"],  # for select fields
                    "min_value": number,  # for number fields
                    "max_value": number,  # for number fields
                    "default": "default_value"
                }
            ]
        }
    ]
}
```

### Section Definitions

#### Metadata Section
- **Purpose**: Basic DataContract identification and ownership
- **Fields**: ID, version, API version, kind, owner, contact, description, status, tags
- **Validation**: Semantic versioning, email format, required fields

#### Scheduling Section
- **Purpose**: Pipeline execution configuration
- **Fields**: Scheduler type, frequency, time, timeout, retry count
- **Validation**: Time format, numeric ranges, scheduler compatibility

#### Technical Ingestion Section
- **Purpose**: Source system connection configuration
- **Fields**: Source type, host, database, target type, target path
- **Validation**: URL format, path validation, connection parameters

#### Functional Ingestion Section
- **Purpose**: Data processing and transformation configuration
- **Fields**: Ingestion type, mode, output format, output path
- **Validation**: Format compatibility, path validation, mode consistency

#### Anonymization Section (Optional)
- **Purpose**: Privacy protection configuration
- **Fields**: Enable flag, default method, field-specific rules
- **Validation**: Method compatibility, field existence

## Import/Export System

### Supported Formats
- **JSON**: Standard ODCS DataContract format
- **YAML**: Human-readable alternative format

### Import Process
1. File format detection and validation
2. Schema compliance verification
3. Data structure normalization
4. Session state population
5. Section completion status update

### Export Process
1. Data completeness validation
2. ODCS schema compliance check
3. Format-specific serialization
4. Download preparation with proper MIME types

## Validation Framework

### Validation Levels

#### Field Validation
- **Type checking**: Data type compliance
- **Format validation**: Email, URL, version format
- **Range validation**: Numeric bounds, string length
- **Pattern matching**: Regular expression validation

#### Section Validation
- **Completeness**: Required field presence
- **Consistency**: Internal field relationships
- **Business rules**: ODCS-specific constraints

#### Cross-Section Validation
- **Dependencies**: Section interdependencies
- **Integration**: Data flow consistency
- **Compliance**: Full ODCS specification adherence

### Error Handling Strategy

```python
{
    "field_errors": {
        "field_name": {
            "type": "error|warning|info",
            "message": "User-friendly error description",
            "suggestion": "Recommended correction"
        }
    },
    "section_errors": [
        {
            "type": "error|warning|info",
            "message": "Section-level issue description",
            "affected_fields": ["field1", "field2"]
        }
    ]
}
```

## Performance Considerations

### State Management Optimization
- **Lazy loading**: Load section configurations on demand
- **Debounced saving**: Batch state updates to reduce I/O
- **Selective updates**: Only persist changed data
- **Compression**: Compress large state objects

### UI Performance
- **Component memoization**: Cache expensive computations
- **Progressive rendering**: Load sections incrementally
- **Optimistic updates**: Update UI before persistence
- **Error boundaries**: Graceful degradation on failures

## Security Considerations

### Data Protection
- **Local storage**: Sensitive data encrypted at rest
- **Session isolation**: User data segregation
- **Input sanitization**: XSS and injection prevention
- **Validation bypass protection**: Server-side validation enforcement

### Privacy Compliance
- **Data minimization**: Store only necessary information
- **Retention policies**: Automatic cleanup of old sessions
- **Audit logging**: Track data access and modifications
- **Consent management**: User control over data persistence

## Accessibility Features

### WCAG 2.1 Compliance
- **Keyboard navigation**: Full keyboard accessibility
- **Screen reader support**: Semantic HTML and ARIA labels
- **Color contrast**: Minimum 4.5:1 contrast ratio
- **Focus management**: Clear focus indicators and logical tab order

### Responsive Accessibility
- **Touch targets**: Minimum 44px touch targets on mobile
- **Zoom support**: 200% zoom without horizontal scrolling
- **Motion preferences**: Respect reduced motion settings
- **Text scaling**: Support for user font size preferences

## Testing Strategy

### Unit Testing
- **Component isolation**: Test individual components in isolation
- **State management**: Verify state transitions and persistence
- **Validation logic**: Test all validation rules and edge cases
- **Form generation**: Verify dynamic form creation

### Integration Testing
- **User workflows**: End-to-end user journey testing
- **Cross-browser compatibility**: Test on major browsers
- **Responsive behavior**: Test on various screen sizes
- **Performance testing**: Load time and interaction responsiveness

### Property-Based Testing

#### Correctness Properties

**Property 1: State Persistence Consistency**
```python
@given(valid_session_state())
def test_state_persistence_roundtrip(state):
    """State saved and loaded should be identical."""
    manager = StateManager()
    manager.save_state_data(state)
    loaded_state = manager.load_state_data()
    assert loaded_state == state
```

**Property 2: Validation Determinism**
```python
@given(section_data())
def test_validation_determinism(data):
    """Validation results should be consistent for identical input."""
    result1 = validate_section_data("metadata", data)
    result2 = validate_section_data("metadata", data)
    assert result1 == result2
```

**Property 3: Form Generation Completeness**
```python
@given(experience_level(), section_name())
def test_form_generation_completeness(level, section):
    """All required fields should be present in generated forms."""
    config = get_wizard_config(section, level)
    required_fields = get_required_fields(section)
    generated_fields = extract_field_keys(config)
    assert all(field in generated_fields for field in required_fields)
```

**Property 4: Navigation Consistency**
```python
@given(experience_level(), completed_sections())
def test_navigation_consistency(level, completed):
    """Navigation availability should be consistent with completion state."""
    for section in ALL_SECTIONS:
        available = is_section_available(section, completed, level)
        if section in completed:
            assert available  # Completed sections should always be available
```

**Property 5: Export-Import Roundtrip**
```python
@given(valid_datacontract())
def test_export_import_roundtrip(datacontract):
    """Exported and re-imported DataContract should be identical."""
    exported_json = export_datacontract(datacontract, "json")
    imported_data = import_datacontract(exported_json, "json")
    assert normalize_datacontract(imported_data) == normalize_datacontract(datacontract)
```

## Implementation Roadmap

### Phase 1: Core Infrastructure
- [x] Main application structure
- [x] State management system
- [x] Basic navigation component
- [x] Wizard framework foundation

### Phase 2: Form Generation System
- [x] Dynamic form field rendering
- [x] Section configuration system
- [x] Basic validation framework
- [ ] Advanced validation rules

### Phase 3: User Experience Enhancement
- [ ] Progressive complexity implementation
- [ ] Responsive design optimization
- [ ] Accessibility improvements
- [ ] Performance optimization

### Phase 4: Advanced Features
- [ ] Import/export functionality
- [ ] Backup and restore system
- [ ] Advanced validation and suggestions
- [ ] Integration with ODCS Agent backend

## Configuration Management

### Environment-Specific Settings
```python
{
    "development": {
        "auto_save_interval": 30,  # seconds
        "debug_mode": True,
        "validation_strict": False
    },
    "production": {
        "auto_save_interval": 10,
        "debug_mode": False,
        "validation_strict": True
    }
}
```

### Feature Flags
- `enable_advanced_validation`: Enhanced validation rules
- `enable_auto_suggestions`: AI-powered field suggestions
- `enable_collaboration`: Multi-user editing support
- `enable_templates`: Pre-built DataContract templates

## Monitoring and Analytics

### User Interaction Metrics
- **Section completion rates**: Track user progress through sections
- **Validation error frequency**: Identify common user mistakes
- **Help usage patterns**: Understand where users need assistance
- **Export success rates**: Monitor successful DataContract generation

### Performance Metrics
- **Page load times**: Monitor application startup performance
- **State save/load times**: Track persistence performance
- **Form rendering times**: Monitor dynamic form generation speed
- **Memory usage**: Track client-side memory consumption

## Cross-Spec Integration

### Dependencies (Required by this spec)
- **odcs-agent-core**: Intelligent conversation management and ODCS guidance
  - Uses: `ODCSAgent`, `AgentResponse`, `ConversationContextManager`
  - Integration: Chat interface processes user messages through ODCSAgent
- **odcs-models-validation**: ODCS schema validation and data structures
  - Uses: `ODCSValidator`, `ValidationResult`, `DataContract`, `MinimalDataContract`
  - Integration: Form validation and YAML generation use ODCS models
- **storage-infrastructure**: Session persistence and configuration management
  - Uses: `StorageManager`, `LocalStorage` for development
  - Integration: StateManager persists user sessions and DataContract state
- **template-knowledge-system**: Template access and example retrieval
  - Uses: `TemplateManager`, `ODCSTemplate` for template browsing
  - Integration: Template selection integrated into document creation workflow

### Provides To (Specs that depend on this)
- **phase1-mvp-integration**: Complete user interface for ODCS creation workflow
  - Provides: Streamlit chat interface with agent integration
  - Integration: Main UI component in MVP integration architecture

### Integration Points
- **Chat Interface**: StreamlitChatIntegration → odcs-agent-core.ODCSAgent
- **Form Validation**: WizardComponent → odcs-models-validation.ODCSValidator
- **State Persistence**: StateManager → storage-infrastructure.StorageManager
- **Template Access**: TemplateSelector → template-knowledge-system.TemplateManager
- **YAML Export**: ExportManager → odcs-models-validation.DataContract serialization

## Future Enhancements

### AI-Powered Features
- **Smart suggestions**: Context-aware field value suggestions
- **Error prediction**: Proactive validation and error prevention
- **Template generation**: AI-generated DataContract templates
- **Natural language input**: Convert descriptions to structured data

### Collaboration Features
- **Multi-user editing**: Real-time collaborative editing
- **Version control**: Track changes and enable rollback
- **Comments and reviews**: Collaborative review workflow
- **Team templates**: Shared organizational templates

### Advanced Integrations
- **Source system discovery**: Automatic source system detection
- **Schema inference**: Automatic schema generation from samples
- **Deployment integration**: Direct deployment to orchestration systems
- **Monitoring integration**: Link to data pipeline monitoring

## Conclusion

The Streamlit Interface design provides a comprehensive, user-centric approach to ODCS DataContract creation. The progressive complexity model ensures accessibility for users of all experience levels while maintaining the power and flexibility required for advanced use cases. The modular architecture enables incremental development and future enhancements while ensuring maintainability and testability.

The design emphasizes user experience through responsive design, real-time validation, and contextual help, while maintaining robust state management and data integrity. The property-based testing approach ensures correctness and reliability across all user interactions and data transformations.