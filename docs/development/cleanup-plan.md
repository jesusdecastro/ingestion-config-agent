# Streamlit App Cleanup Plan

## Objective
Remove redundant wizard-based app and keep only the IDE-based session management app.

## Files to Remove

### Main Applications
- ❌ `src/odcs_agent/interface/streamlit_app.py` - Wizard app (1020 lines)
- ❌ `src/odcs_agent/interface/state_manager.py` - Only used by wizard
- ❌ `src/odcs_agent/interface/session_manager.py` - Only used by wizard

### Components (Wizard-only)
- ❌ `src/odcs_agent/interface/components/welcome.py` - Experience level selection
- ❌ `src/odcs_agent/interface/components/wizard.py` - Section wizard forms
- ❌ `src/odcs_agent/interface/components/navigation.py` - Section navigation
- ❌ `src/odcs_agent/interface/components/progress.py` - Section progress tracker

### Shared Components (Check Usage)
- ❓ `src/odcs_agent/interface/components/chat.py` - Used by wizard, check if IDE needs it
- ❓ `src/odcs_agent/interface/components/native_chat.py` - Check usage

## Files to Keep

### Main Application
- ✅ `src/odcs_agent/interface/streamlit_app_ide.py` - IDE app (914 lines)
- ✅ `run_ide.py` - Entry point

### Components (IDE-only)
- ✅ `src/odcs_agent/interface/components/welcome_ide.py` - Workspace/session welcome
- ✅ `src/odcs_agent/interface/components/session_selector.py` - Session management
- ✅ `src/odcs_agent/interface/components/template_selector.py` - Template selection
- ✅ `src/odcs_agent/interface/components/ide.py` - Code editor

## Verification Steps

### 1. Check chat.py usage
```python
# streamlit_app.py uses:
from .components.chat import render_chat_interface, render_chat_sidebar

# streamlit_app_ide.py uses:
# ??? Need to check
```

### 2. Check test dependencies
- Tests in `tests/unit/interface/` may reference wizard app
- Need to update or remove those tests

### 3. Check documentation references
- README.md
- docs/design/
- .kiro/specs/

## Execution Plan

1. ✅ Create comparison analysis (DONE)
2. ⏳ Verify chat component usage
3. ⏳ Check test dependencies
4. ⏳ Remove wizard app files
5. ⏳ Remove wizard components
6. ⏳ Update documentation
7. ⏳ Update tests
8. ⏳ Verify IDE app still works

## Risk Assessment

### Low Risk
- Removing wizard app - completely separate from IDE
- Removing wizard components - not imported by IDE

### Medium Risk
- chat.py - might be shared, need to verify
- Tests - may need updates

### Zero Risk
- IDE app is untouched
- Entry point (run_ide.py) unchanged
