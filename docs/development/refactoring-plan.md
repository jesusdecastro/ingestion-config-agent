# IDE App Refactoring Plan

## Current State

**File**: `streamlit_app_ide.py` (914 lines)
**Problem**: Monolithic class with too many responsibilities

## Analysis

### Current Responsibilities (All in ODCSIDEApp)
1. **Page Configuration** - Streamlit setup
2. **Session State Management** - Initialize and manage state
3. **CSS Styling** - 350+ lines of CSS
4. **View Rendering** - 4 different views (welcome, session selector, template selector, editor)
5. **Agent Management** - Initialize and cache AI agent
6. **Session Persistence** - Save/load/auto-save sessions
7. **Template Management** - Create sessions from templates
8. **Completion Calculation** - ODCS contract validation

### Code Metrics
- **Total Lines**: 914
- **CSS Lines**: ~350 (38%)
- **Class Methods**: 15
- **Responsibilities**: 8 (should be 1-2)

## Refactoring Strategy

### Split into Focused Modules

```
src/odcs_agent/interface/
├── streamlit_app_ide.py          # Main app (orchestration only)
├── app/
│   ├── __init__.py
│   ├── config.py                 # Page config and setup
│   ├── state.py                  # Session state management
│   ├── styles.py                 # CSS styling
│   └── views.py                  # View rendering logic
├── services/
│   ├── __init__.py
│   ├── agent_service.py          # Agent initialization and caching
│   ├── session_service.py        # Session CRUD operations
│   └── validation_service.py     # Completion calculation
└── components/                    # Existing components (keep as-is)
    ├── welcome_ide.py
    ├── session_selector.py
    ├── template_selector.py
    ├── ide.py
    └── native_chat.py
```

## Refactoring Steps

### Phase 1: Extract Services (High Value, Low Risk)

#### 1.1 Create `services/agent_service.py`
**Extract**:
- `_get_or_initialize_agent_cached()`
- `_initialize_agent()`

**Benefits**:
- Reusable agent management
- Easier testing
- Clear separation of concerns

#### 1.2 Create `services/session_service.py`
**Extract**:
- `_create_new_session_from_template()`
- `_save_session()`
- `_auto_save_session()`
- `_load_session()`

**Benefits**:
- Centralized session management
- Easier to add S3 storage later
- Testable without Streamlit

#### 1.3 Create `services/validation_service.py`
**Extract**:
- `_calculate_completion()`

**Benefits**:
- Pure function, easy to test
- Can be used by other components

### Phase 2: Extract App Infrastructure (Medium Value, Low Risk)

#### 2.1 Create `app/config.py`
**Extract**:
- `_setup_page_config()`

**Benefits**:
- Centralized configuration
- Easy to modify page settings

#### 2.2 Create `app/state.py`
**Extract**:
- `_initialize_session_state()`
- State defaults dictionary

**Benefits**:
- Clear state schema
- Easier to add new state variables

#### 2.3 Create `app/styles.py`
**Extract**:
- `_apply_custom_css()` (350 lines!)

**Benefits**:
- Massive reduction in main file
- Easier to update styles
- Could move to separate CSS file later

### Phase 3: Extract View Logic (Lower Priority)

#### 3.1 Create `app/views.py`
**Extract**:
- `_render_welcome_view()`
- `_render_session_selector_view()`
- `_render_template_selector_view()`
- `_render_editor_view()`
- `_add_unsaved_changes_protection()`

**Benefits**:
- Cleaner main app
- View logic grouped together

**Note**: Keep in main app for now if time-constrained

## Target Architecture

### streamlit_app_ide.py (Simplified)
```python
"""Main ODCS IDE application - orchestration only."""

from .app.config import setup_page_config
from .app.state import initialize_session_state
from .app.styles import apply_custom_css
from .app.views import (
    render_welcome_view,
    render_session_selector_view,
    render_template_selector_view,
    render_editor_view,
)
from .services.agent_service import AgentService
from .services.session_service import SessionService

class ODCSIDEApp:
    """Main ODCS IDE application - orchestration only."""
    
    def __init__(self):
        self.config = get_config()
        setup_page_config()
        initialize_session_state()
        self.agent_service = AgentService(self.config)
        self.session_service = SessionService()
    
    def run(self) -> None:
        """Run the main IDE application."""
        apply_custom_css()
        
        # State machine
        if not st.session_state.get("storage_configured"):
            render_welcome_view()
        elif st.session_state.get("show_template_modal"):
            render_template_selector_view(self.session_service)
        elif not st.session_state.get("current_session"):
            render_session_selector_view(self.session_service)
        else:
            render_editor_view(self.agent_service, self.session_service)
        
        # Auto-save
        if st.session_state.get("auto_save_enabled"):
            self.session_service.auto_save()
```

**Result**: ~100 lines (down from 914!)

## Implementation Order

### Priority 1: Services (Do First)
1. ✅ Create `services/__init__.py`
2. ✅ Create `services/validation_service.py` (easiest, pure function)
3. ✅ Create `services/session_service.py` (high value)
4. ✅ Create `services/agent_service.py` (high value)

### Priority 2: App Infrastructure
5. ✅ Create `app/__init__.py`
6. ✅ Create `app/styles.py` (biggest win - 350 lines!)
7. ✅ Create `app/config.py`
8. ✅ Create `app/state.py`

### Priority 3: Views (Optional)
9. ⏳ Create `app/views.py` (if time permits)

## Benefits

### Code Quality
- ✅ Single Responsibility Principle
- ✅ Easier to test (services are pure)
- ✅ Better organization
- ✅ Reduced cognitive load

### Maintainability
- ✅ Changes isolated to specific modules
- ✅ Easier to find code
- ✅ Clear dependencies
- ✅ Better documentation

### Scalability
- ✅ Easy to add new services
- ✅ Can swap implementations (e.g., S3 storage)
- ✅ Parallel development possible

## Testing Strategy

### Services (Easy to Test)
```python
# test_session_service.py
def test_save_session():
    service = SessionService()
    session_data = {...}
    assert service.save_session(session_data) == True

# test_validation_service.py
def test_calculate_completion():
    content = "dataContractSpecification: 1.0.0..."
    assert calculate_completion(content) == 60
```

### Main App (Integration Tests)
```python
# test_streamlit_app_ide.py
def test_app_initialization():
    app = ODCSIDEApp()
    assert app.config is not None
    assert app.agent_service is not None
```

## Risk Assessment

### Low Risk
- ✅ Extracting services (no Streamlit dependencies)
- ✅ Extracting styles (pure CSS)
- ✅ Extracting config (simple function)

### Medium Risk
- ⚠️ Extracting views (Streamlit state dependencies)

### Mitigation
- Start with services (low risk, high value)
- Test after each extraction
- Keep git commits small and focused

## Success Criteria

### Phase 1 Complete
- [ ] Services extracted and tested
- [ ] Main app uses services
- [ ] App still works (manual test)
- [ ] Code reduced by ~300 lines

### Phase 2 Complete
- [ ] App infrastructure extracted
- [ ] Main app < 200 lines
- [ ] All tests passing
- [ ] Documentation updated

### Phase 3 Complete (Optional)
- [ ] Views extracted
- [ ] Main app < 100 lines
- [ ] Clean architecture achieved

## Timeline

- **Phase 1**: 30-45 minutes (services)
- **Phase 2**: 20-30 minutes (infrastructure)
- **Phase 3**: 30-45 minutes (views, optional)

**Total**: 1-2 hours for complete refactoring

## Next Steps

1. Create service modules
2. Extract and test each service
3. Update main app to use services
4. Verify app still works
5. Create infrastructure modules
6. Update main app
7. Final testing and documentation
