# Agent-IDE Integration: Critical Flow

## Core Workflow (The Only Thing That Matters for PoC)

```
1. Agent analyzes user request
2. Agent proposes changes (creates new YAML content)
3. User reviews proposal
4. User accepts → IDE content updated
   OR
   User rejects → IDE content unchanged
```

## Critical Integration Points

### 1. Agent Creates Proposal (native_chat.py)

**Location**: `src/odcs_agent/interface/components/native_chat.py`

**Key Code**:
```python
# Agent generates modified content
modified_content = agent.process_message(user_message, current_content)

# Store in session state for approval
st.session_state.pending_approval = {
    "new_content": modified_content,      # ← The proposed YAML
    "reason": modification_reason,         # ← Why the change
    "original_content": current_content    # ← For comparison
}
```

**Critical Variables**:
- `st.session_state.pending_approval` - Holds proposal until user decides
- `new_content` - The actual YAML the agent wants to apply
- `original_content` - Current editor content (for diff)

### 2. User Reviews Proposal (native_chat.py + ide.py)

**Rendered in TWO places**:
1. `native_chat.py` - Below chat (primary location)
2. `ide.py` - Banner above editor (secondary alert)

**Key UI Elements**:
```python
# Show diff/preview
st.code(new_content, language="yaml")

# Accept button
if st.button("✅ Accept"):
    session_data["content"] = new_content  # ← CRITICAL: Update editor
    session_data["has_unsaved_changes"] = True
    del st.session_state.pending_approval
    st.rerun()

# Reject button  
if st.button("❌ Reject"):
    del st.session_state.pending_approval  # ← Just clear, no update
    st.rerun()
```

### 3. IDE Updates Content (ide.py)

**Location**: `src/odcs_agent/interface/components/ide.py`

**Key Code**:
```python
def _render_editor_pane(session_data: dict[str, Any]) -> None:
    # Editor shows current content
    updated_content = st.text_area(
        "Contract Content",
        value=session_data.get("content", ""),  # ← This gets updated on accept
        height=600
    )
    
    # Detect manual edits
    if updated_content != current_content:
        session_data["content"] = updated_content
        session_data["has_unsaved_changes"] = True
```

## Data Flow Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                    Session State                             │
│  ┌────────────────────────────────────────────────────┐    │
│  │ current_session: {                                  │    │
│  │   content: "current YAML",      ← Editor reads this │    │
│  │   has_unsaved_changes: bool                         │    │
│  │ }                                                    │    │
│  │                                                      │    │
│  │ pending_approval: {             ← Agent writes this │    │
│  │   new_content: "proposed YAML",                     │    │
│  │   reason: "why",                                    │    │
│  │   original_content: "old YAML"                      │    │
│  │ }                                                    │    │
│  └────────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────────┘
                    ↓                           ↓
        ┌───────────────────┐       ┌──────────────────┐
        │   IDE Component   │       │  Chat Component  │
        │   (ide.py)        │       │ (native_chat.py) │
        └───────────────────┘       └──────────────────┘
                ↓                           ↓
        Shows current content       Shows proposal UI
        Detects manual edits        Handles accept/reject
```

## Critical Session State Variables

### `st.session_state.current_session`
```python
{
    "id": "session_id",
    "content": "YAML content",           # ← THE CRITICAL FIELD
    "has_unsaved_changes": bool,
    "chat_history": [],
    # ... other metadata
}
```

### `st.session_state.pending_approval`
```python
{
    "new_content": "proposed YAML",      # ← What agent wants to apply
    "reason": "explanation",
    "original_content": "current YAML"   # ← For comparison
}
```

## Accept Flow (Step by Step)

```python
# 1. User clicks "Accept" button
if st.button("✅ Accept"):
    
    # 2. Update session content with proposal
    session_data["content"] = approval_data["new_content"]
    
    # 3. Mark as unsaved
    session_data["has_unsaved_changes"] = True
    
    # 4. Clear pending approval
    del st.session_state.pending_approval
    
    # 5. Rerun to refresh UI
    st.rerun()
    
# Result: Editor now shows new content on next render
```

## Reject Flow (Step by Step)

```python
# 1. User clicks "Reject" button
if st.button("❌ Reject"):
    
    # 2. Clear pending approval (no content update!)
    del st.session_state.pending_approval
    
    # 3. Rerun to refresh UI
    st.rerun()
    
# Result: Editor still shows original content
```

## Agent Integration Requirements

### What the Agent MUST Do

1. **Analyze** user request + current content
2. **Generate** complete new YAML content
3. **Store** in `st.session_state.pending_approval`
4. **Provide** reason for changes

### What the Agent MUST NOT Do

- ❌ Directly modify `session_data["content"]`
- ❌ Skip the approval flow
- ❌ Generate partial content
- ❌ Forget to set `pending_approval`

## Testing the Integration

### Manual Test Flow

1. **Open IDE** with a session
2. **Type in chat**: "Add a new field called 'description'"
3. **Agent responds** with proposal
4. **Verify**: Proposal UI appears
5. **Click Accept**: Editor updates
6. **Verify**: New content in editor
7. **Type in chat**: "Remove that field"
8. **Click Reject**: Editor unchanged

### Critical Test Cases

```python
# Test 1: Accept updates editor
def test_accept_proposal():
    st.session_state.pending_approval = {
        "new_content": "new YAML",
        "reason": "test",
        "original_content": "old YAML"
    }
    # Click accept
    assert session_data["content"] == "new YAML"
    assert "pending_approval" not in st.session_state

# Test 2: Reject keeps original
def test_reject_proposal():
    original = session_data["content"]
    st.session_state.pending_approval = {...}
    # Click reject
    assert session_data["content"] == original
    assert "pending_approval" not in st.session_state

# Test 3: Manual edit clears proposal
def test_manual_edit_clears_proposal():
    st.session_state.pending_approval = {...}
    # User types in editor
    session_data["content"] = "manually edited"
    # Proposal should be cleared
    assert "pending_approval" not in st.session_state
```

## Common Issues and Solutions

### Issue 1: Proposal Not Showing
**Symptom**: Agent responds but no approval UI
**Cause**: `pending_approval` not set correctly
**Fix**: Verify agent sets all required fields

### Issue 2: Accept Doesn't Update Editor
**Symptom**: Click accept but editor unchanged
**Cause**: Not calling `st.rerun()` after update
**Fix**: Always rerun after state change

### Issue 3: Content Lost on Reject
**Symptom**: Reject clears editor content
**Cause**: Accidentally updating `session_data["content"]`
**Fix**: Only clear `pending_approval`, don't touch content

## Performance Considerations

### Current Approach (Good for PoC)
- Store full YAML in session state
- Simple accept/reject logic
- Immediate UI update

### Future Optimizations (Not for PoC)
- Diff-based updates (only changed lines)
- Undo/redo stack
- Optimistic UI updates
- Streaming agent responses

## File Organization (Clean Names)

```
src/odcs_agent/interface/
├── ide.py                    # Main IDE app (not streamlit_app_ide)
├── app/
│   ├── config.py
│   ├── state.py
│   └── styles.py
├── services/
│   ├── agent_service.py      # Agent initialization
│   ├── session_service.py    # Session persistence
│   └── validation_service.py
└── components/
    ├── editor.py             # Editor pane (from ide.py)
    ├── chat.py               # Chat pane (from native_chat.py)
    ├── welcome.py            # Welcome screen
    ├── session_selector.py
    └── template_selector.py
```

## Next Steps for PoC

### Priority 1: Core Flow Works
- ✅ Agent can propose changes
- ✅ User can accept/reject
- ✅ Editor updates on accept
- ✅ Editor unchanged on reject

### Priority 2: User Experience
- ⏳ Clear visual feedback
- ⏳ Diff view (show what changed)
- ⏳ Undo last accept

### Priority 3: Robustness
- ⏳ Handle invalid YAML proposals
- ⏳ Validate before accept
- ⏳ Error recovery

## Conclusion

**The ONLY critical integration** is:
1. Agent sets `st.session_state.pending_approval`
2. User clicks accept/reject
3. On accept: `session_data["content"] = new_content`
4. On reject: Clear `pending_approval`

Everything else is UI polish. Focus on making this flow bulletproof.
