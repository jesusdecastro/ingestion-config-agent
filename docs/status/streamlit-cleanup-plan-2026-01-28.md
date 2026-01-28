# Streamlit Cleanup Execution Plan

**Date**: 2026-01-28  
**Status**: Ready to Execute  
**Priority**: HIGH

## Findings Summary

### Active Components (KEEP)
- ✅ `streamlit_app_ide.py` - Current IDE (used by `run_ide.py`)
- ✅ `native_chat.py` - Current chat (imported by `professional_editor.py`)
- ✅ `professional_editor.py` - Current editor
- ✅ `welcome_ide.py` - IDE welcome
- ✅ `session_selector.py` - Session management
- ✅ `template_selector.py` - Template selection

### Deprecated Components (REMOVE/DEPRECATE)
- ❌ `streamlit_app.py` - Old wizard app (has tests, used in docs)
- ❌ `chat.py` - Old chat (imported by `streamlit_app.py`)
- ❌ `enhanced_chat.py` - Duplicate chat
- ❌ `professional_chat.py` - Duplicate chat
- ❌ `streaming_chat.py` - Duplicate chat
- ❌ `ide.py` - Old IDE (imported by `streamlit_app.py`)
- ❌ `ide_editor.py` - Duplicate IDE
- ❌ `welcome.py` - Old welcome
- ❌ `wizard.py` - Old wizard (imported by `streamlit_app.py`)
- ❌ `guided_journey.py` - Old journey

## Decision: Keep Legacy App

**Reason**: 
- `streamlit_app.py` has unit tests (`test_streamlit_app.py`)
- Referenced in multiple docs as "legacy app"
- Some users may still use it
- Removing would break tests

**Action**: Mark as LEGACY, don't remove yet

## Cleanup Actions

### Phase 1: Fix Duplication in Active Code

#### Action 1.1: Fix Status Indicator Duplication in native_chat.py

**Issue**: Status indicator shows "✅✅ Connected" (double checkmark)

**File**: `src/odcs_agent/interface/components/native_chat.py` line 130

**Current**:
```python
if status_type == "success":
    st.success(f"{icon} {text}", icon="✅")  # ❌ Double checkmark!
```

**Fix**:
```python
if status_type == "success":
    st.success(f"{icon} {text}")  # ✅ Single checkmark
```

**Reason**: `st.success()` already adds a checkmark icon, passing `icon="✅"` adds a second one.

#### Action 1.2: Same fix for error and info

**Lines 132-137**:
```python
elif status_type == "error":
    st.error(f"{icon} {text}", icon="❌")  # ❌ Remove icon parameter
    
else:
    st.info(f"{icon} {text}", icon="⏳")  # ❌ Remove icon parameter
```

### Phase 2: Mark Legacy Components

#### Action 2.1: Add deprecation notice to old app

**File**: `src/odcs_agent/interface/streamlit_app.py`

Add at top:
```python
"""
LEGACY APPLICATION - DEPRECATED

This is the original wizard-based ODCS application.
For new development, use streamlit_app_ide.py instead.

This file is kept for:
- Backward compatibility
- Existing unit tests
- Users who prefer wizard interface

Will be removed in future version.
"""
```

#### Action 2.2: Add deprecation warnings to old components

**Files to update**:
- `chat.py`
- `enhanced_chat.py`
- `professional_chat.py`
- `streaming_chat.py`
- `ide.py`
- `ide_editor.py`
- `welcome.py`
- `wizard.py`
- `guided_journey.py`

Add to each:
```python
"""
DEPRECATED COMPONENT

This component is deprecated and will be removed in a future version.
Use the following instead:
- For chat: native_chat.py
- For editor: professional_editor.py
- For welcome: welcome_ide.py
"""

import warnings

warnings.warn(
    f"{__name__} is deprecated. Use native_chat.py instead.",
    DeprecationWarning,
    stacklevel=2
)
```

### Phase 3: Update Documentation

#### Action 3.1: Update README

Add section:
```markdown
## Component Status

### Active Components (Use These)
- IDE: `streamlit_app_ide.py`
- Chat: `native_chat.py`
- Editor: `professional_editor.py`
- Welcome: `welcome_ide.py`

### Legacy Components (Deprecated)
- Old App: `streamlit_app.py` (wizard-based)
- Old Chat: `chat.py`, `enhanced_chat.py`, `professional_chat.py`
- Old IDE: `ide.py`, `ide_editor.py`

Use legacy components only if you need the wizard interface.
```

#### Action 3.2: Create migration guide

**File**: `docs/guides/component-migration-guide.md`

Content:
- How to migrate from old to new components
- API differences
- Breaking changes
- Examples

### Phase 4: Extract Common Code

#### Action 4.1: Create common utilities

**File**: `src/odcs_agent/interface/components/common.py`

Extract:
- Status indicator logic
- Validation badge rendering
- Common styling constants
- Shared helper functions

#### Action 4.2: Update imports

Update active components to import from `common.py`:
- `native_chat.py`
- `professional_editor.py`
- `welcome_ide.py`

## Execution Order

1. **Immediate** (Today):
   - Fix double checkmark in `native_chat.py` ✅
   - Add deprecation notice to `streamlit_app.py`
   - Update audit documentation

2. **This Week**:
   - Add deprecation warnings to all old components
   - Update README with component status
   - Create migration guide

3. **Next Week**:
   - Extract common utilities
   - Update imports
   - Run full test suite

4. **Future** (After migration period):
   - Remove deprecated components
   - Remove legacy app
   - Clean up tests

## Risk Assessment

### Low Risk
- Adding deprecation warnings (no breaking changes)
- Fixing double checkmark (visual fix only)
- Documentation updates

### Medium Risk
- Extracting common code (need thorough testing)
- Updating imports (could break if done wrong)

### High Risk
- Removing deprecated files (breaking change)
- Removing legacy app (affects users)

## Success Metrics

- ✅ No duplicate status indicators
- ✅ Clear documentation of what to use
- ✅ Deprecation warnings in place
- ✅ Common code extracted
- ✅ All tests passing
- ✅ No breaking changes for current users

## Rollback Plan

If issues arise:
1. Revert git commits
2. Restore deprecated components
3. Document issues
4. Plan alternative approach

## Next Steps

1. Execute Phase 1 (fix double checkmark)
2. Test thoroughly
3. Commit changes
4. Execute Phase 2 (deprecation notices)
5. Update documentation
