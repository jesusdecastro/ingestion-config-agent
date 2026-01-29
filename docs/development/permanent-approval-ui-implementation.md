# Permanent Approval UI Implementation - January 29, 2026

## Problem with Previous Approach

The conditional rendering approach with `st.rerun()` was unreliable:

1. **Timing issues**: Banner rendered before state was set
2. **Rerun complexity**: Async context made reruns unpredictable
3. **User frustration**: Buttons never appeared despite agent working correctly

## New Approach: Permanent UI Elements

### Core Principle

**Always render UI elements, enable/disable based on state.**

This is more reliable than conditional rendering because:
- No dependency on rerun timing
- Streamlit's natural render cycle handles updates
- UI is always present, just changes appearance
- More predictable behavior

### Implementation

#### Before (Conditional Rendering)
```python
# ❌ UNRELIABLE - Only renders when condition is true
if st.session_state.get("pending_approval"):
    _render_approval_banner(session_data)
    # Buttons only exist when condition is true
```

#### After (Permanent UI)
```python
# ✅ RELIABLE - Always renders, changes appearance
def _render_permanent_approval_ui(session_data):
    has_pending = st.session_state.get("pending_approval") is not None
    
    if has_pending:
        # Show active state with buttons
        st.markdown("🔴 PROMINENT BANNER")
        col1, col2 = st.columns(2)
        with col1:
            if st.button("✅ Accept"):
                # Handle accept
        with col2:
            if st.button("❌ Reject"):
                # Handle reject
    else:
        # Show placeholder state
        st.markdown("💬 Waiting for proposals...")
```

### Key Changes

#### 1. Always Visible UI
The approval section is **always rendered** in `ide.py`:

```python
# In render_ide()
_render_permanent_approval_ui(session_data)  # Always called
```

#### 2. State-Based Appearance

**When `pending_approval` exists**:
- Prominent red Santander banner
- Clear "Review and Accept/Reject" message
- Two large action buttons
- Expandable content preview

**When `pending_approval` is None**:
- Subtle gray placeholder
- Message: "Agent proposals will appear here"
- No buttons (not disabled, just not shown in placeholder)

#### 3. No Manual Reruns

The agent simply sets the state:

```python
# In native_chat.py
st.session_state.pending_approval = {
    "new_content": modified_content,
    "reason": modification_reason,
    "original_content": current_content,
}
# No st.rerun() needed - Streamlit handles it
```

Streamlit's natural render cycle picks up the state change on the next interaction.

### Benefits

1. **Reliability**: UI always exists, no timing issues
2. **Simplicity**: No complex rerun logic
3. **Predictability**: Behavior is consistent
4. **User Experience**: Clear visual feedback at all times
5. **Maintainability**: Easier to understand and debug

### Visual Design

#### Active State (has pending_approval)
```
┌─────────────────────────────────────────────────────┐
│ 📝 Agent Proposal Ready - Review and Accept/Reject │ ← Red banner
├─────────────────────────────────────────────────────┤
│ ℹ️ Changes: Added customer_id field                 │
├─────────────────────────────────────────────────────┤
│ Review the proposed changes:                        │
│ [✅ Accept Changes] [❌ Reject]                      │ ← Large buttons
├─────────────────────────────────────────────────────┤
│ ▼ 📄 Preview Content                                │ ← Expandable
└─────────────────────────────────────────────────────┘
```

#### Placeholder State (no pending_approval)
```
┌─────────────────────────────────────────────────────┐
│ 💬 Agent proposals will appear here for review      │ ← Gray subtle
└─────────────────────────────────────────────────────┘
```

### Code Structure

```
src/odcs_agent/interface/components/
├── ide.py
│   └── _render_permanent_approval_ui()  ← Main function
│       ├── Check has_pending
│       ├── Render active state OR placeholder
│       └── Handle button clicks
│
└── native_chat.py
    └── _handle_streaming_in_container()
        └── Set st.session_state.pending_approval
            (No rerun needed)
```

### Testing

#### Test Case 1: Initial State
1. Open IDE
2. **Expected**: Gray placeholder visible
3. **Expected**: Message "Agent proposals will appear here"

#### Test Case 2: Agent Proposes Changes
1. User asks: "Add a field"
2. Agent processes and sets `pending_approval`
3. User sends another message or clicks anywhere
4. **Expected**: Red banner appears
5. **Expected**: Two buttons visible: "✅ Accept Changes" and "❌ Reject"

#### Test Case 3: Accept Changes
1. User clicks "✅ Accept Changes"
2. **Expected**: Content updates in editor
3. **Expected**: Banner returns to placeholder state
4. **Expected**: Success message appears

#### Test Case 4: Reject Changes
1. User clicks "❌ Reject"
2. **Expected**: Editor unchanged
3. **Expected**: Banner returns to placeholder state
4. **Expected**: Info message appears

### Migration Notes

#### Removed Code
- `st.rerun()` calls after setting `pending_approval`
- `needs_rerun` flag logic
- Conditional banner rendering in `ide.py`
- Duplicate banner in `native_chat.py`

#### Added Code
- `_render_permanent_approval_ui()` function
- Placeholder state rendering
- State-based appearance logic

### Performance Considerations

**Concern**: Rendering UI on every cycle even when not needed?

**Answer**: Minimal impact because:
- Placeholder is very lightweight (one markdown element)
- Active state only renders when actually needed
- Streamlit caches component rendering efficiently
- No expensive operations in the render function

### Future Enhancements

1. **Animation**: Fade-in effect when transitioning from placeholder to active
2. **Sound**: Optional notification sound when proposal appears
3. **Keyboard Shortcuts**: 
   - `Ctrl+Enter` to accept
   - `Esc` to reject
4. **Diff View**: Side-by-side comparison in preview
5. **History**: Track all proposals (accepted/rejected)

### Lessons Learned

1. **Streamlit Best Practice**: Permanent UI > Conditional rendering
2. **State Management**: Let Streamlit handle render cycles
3. **User Experience**: Always show where actions will appear
4. **Debugging**: Permanent UI is easier to debug (always visible in inspector)
5. **Reliability**: Simpler code = fewer bugs

### Related Files

- `src/odcs_agent/interface/components/ide.py` - Main implementation
- `src/odcs_agent/interface/components/native_chat.py` - State setting
- `docs/development/agent-proposal-banner-fix.md` - Previous approach (deprecated)

### Status

✅ **IMPLEMENTED** - Permanent approval UI now active in IDE

The approval section is always visible:
- Placeholder when no proposals
- Active banner with buttons when proposals exist
- No manual reruns needed
- Reliable, predictable behavior

### Testing Instructions

**Test the approval UI:**

1. Open IDE at http://localhost:8501
2. Send prompt: "Haz un ODCS base de ejemplo y ponlo en el IDE"
3. Verify:
   - Gray placeholder visible initially
   - Red banner appears after agent responds
   - Accept/Reject buttons are visible and clickable
   - Clicking Accept applies changes to editor
   - Clicking Reject dismisses proposal

**Test the macOS-style design:**

1. Check overall appearance matches macOS aesthetic
2. Verify format selector text is visible
3. Check button alignment and sizing
4. Verify responsive behavior on different screen sizes
5. Test all interactive elements (buttons, inputs, etc.)

---

**Implemented By**: Kiro AI Assistant  
**Date**: January 29, 2026  
**Approach**: Permanent UI with state-based appearance  
**Status**: Ready for user testing - IDE restarted with new CSS
