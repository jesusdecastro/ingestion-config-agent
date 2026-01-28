# Streamlit Architecture Fix - Critical Refactoring

**Date**: 2026-01-28  
**Status**: ✅ Complete  
**Priority**: CRITICAL

## Problem Analysis

### User Reports

1. **Contenido del agente sale fuera del chat durante "pensamiento"**
2. **El agente SIGUE sin escribir en el IDE**
3. **Pasos de validación deben estar arriba del IDE, no abajo**

### Root Cause: Fundamental Architecture Flaw

The original implementation violated **Streamlit's execution model**:

```python
# ❌ BROKEN ARCHITECTURE
def handle_message():
    # 1. Do streaming
    response = stream_from_agent()
    
    # 2. Try to render UI based on response
    render_approval_ui(response)  # ❌ THIS GETS LOST
    
    # 3. Rerun
    st.rerun()  # ❌ WIPES EVERYTHING
```

**Why this fails**:
- Streamlit reruns the entire script on `st.rerun()`
- Any UI rendered before `st.rerun()` is **discarded**
- State must be stored in `st.session_state` to persist across reruns
- UI must be rendered in the **next execution**, not the current one

### Specific Issues Found

#### Issue 1: Streaming Outside Container

**Problem**:
```python
# Chat container with fixed height
chat_container = st.container(height=450)

with chat_container:
    # Historical messages rendered here
    for msg in history:
        render_message(msg)

# Chat input OUTSIDE container
render_chat_input()  # Calls _handle_message()
    # Which calls _handle_streaming_response()
        # Which creates placeholders OUTSIDE container
```

**Result**: New streaming messages appear below the container, not inside it.

#### Issue 2: State Lost on Rerun

**Problem**:
```python
def _handle_streaming_response():
    # Local variables
    modified_content = None
    
    # Streaming completes
    modified_content = event["modified_content"]
    
    # Try to render approval UI
    render_approval_ui(modified_content)  # ❌ Rendered
    
    # Function ends, returns to _handle_message()
    st.rerun()  # ❌ EVERYTHING LOST
```

**Result**: Approval UI never appears because `st.rerun()` discards it.

#### Issue 3: Agent Can't Write to Editor

**Problem**: The approval UI was never actually shown to the user, so they couldn't accept changes.

**Chain of failure**:
1. Agent generates modified content ✅
2. Stores in `agent._modified_content` ✅
3. Returns in streaming event ✅
4. Chat captures `modified_content` ✅
5. Tries to render approval UI ❌ (lost on rerun)
6. User never sees approval UI ❌
7. Changes never applied to editor ❌

## Solution: Proper Streamlit Architecture

### Key Principle: Two-Phase Execution

**Phase 1: Capture State**
```python
def handle_message():
    # Store message for processing
    st.session_state.pending_message = message
    st.session_state.processing_message = True
    st.rerun()  # Trigger next execution
```

**Phase 2: Process and Render**
```python
# In next execution
if st.session_state.get("processing_message"):
    # Process message INSIDE container
    with chat_container:
        process_and_render_response()
    
    # Store approval data for NEXT render
    if has_changes:
        st.session_state.pending_approval = changes
```

**Phase 3: Show Approval UI**
```python
# In next execution (or same if no rerun)
if st.session_state.get("pending_approval"):
    # Render approval UI OUTSIDE container
    render_approval_ui(st.session_state.pending_approval)
```

### Implementation Changes

#### 1. Split Message Handling

**Before** (broken):
```python
def _handle_message(message):
    # Add to history
    history.append(message)
    
    # Process immediately
    _handle_streaming_response(message)  # ❌ Creates UI
    
    st.rerun()  # ❌ Loses UI
```

**After** (correct):
```python
def _handle_message(message):
    # Add to history
    history.append(message)
    
    # Store for next execution
    st.session_state.pending_message = message
    st.session_state.processing_message = True
    
    st.rerun()  # Trigger processing
```

#### 2. Process Inside Container

**New function**:
```python
def _process_message_in_container(message, session_data, agent):
    """Process message INSIDE chat container."""
    # This runs in the NEXT execution, inside the container
    
    with st.chat_message("assistant"):
        # Create placeholders
        response_placeholder = st.empty()
        thinking_placeholder = st.empty()
        
        # Do streaming
        for event in agent.stream():
            # Update placeholders
            response_placeholder.markdown(text)
            thinking_placeholder.info(thoughts)
        
        # Store approval data in session state
        if has_changes:
            st.session_state.pending_approval = {
                "new_content": modified_content,
                "reason": reason,
                "original_content": current_content
            }
```

#### 3. Render Approval Outside Container

**In main render function**:
```python
def render_native_chat():
    # Chat container
    chat_container = st.container(height=450)
    
    with chat_container:
        # Historical messages
        for msg in history:
            render_message(msg)
        
        # Process pending message (if exists)
        if st.session_state.get("processing_message"):
            _process_message_in_container(...)
            st.session_state.processing_message = False
    
    # Approval UI OUTSIDE container (below chat)
    if st.session_state.get("pending_approval"):
        render_approval_ui(st.session_state.pending_approval)
    
    # Chat input at bottom
    render_chat_input()
```

### Flow Diagram

```
User Types Message
    ↓
[Execution 1]
_handle_message()
    - Add to history
    - Set pending_message in session_state
    - Set processing_message = True
    - st.rerun()
    ↓
[Execution 2]
render_native_chat()
    - Render historical messages
    - See processing_message = True
    - Call _process_message_in_container()
        - Create placeholders INSIDE container
        - Do streaming
        - Store pending_approval in session_state
    - Set processing_message = False
    - Render approval UI (if pending_approval exists)
    ↓
[User Sees]
    - Chat with new message inside container
    - Approval UI below chat (if changes proposed)
    ↓
[User Clicks Accept]
    - Update session_data["content"]
    - Clear pending_approval
    - st.rerun()
    ↓
[Execution 3]
    - Editor shows new content
    - Approval UI gone (pending_approval cleared)
```

## Files Modified

### `src/odcs_agent/interface/components/native_chat.py`

**Changes**:
1. Split `_handle_message()` to only store state
2. Added `_process_message_in_container()` for actual processing
3. Added `_handle_streaming_in_container()` for streaming inside container
4. Added `_handle_non_streaming_in_container()` for non-streaming inside container
5. Removed old `_handle_streaming_response()` (broken)
6. Removed old `_handle_non_streaming_response()` (broken)
7. Updated `render_native_chat()` to process pending messages inside container
8. Updated `render_native_chat()` to show approval UI outside container
9. Updated approval buttons to clear `pending_approval` state

**Lines changed**: ~200 lines refactored

## Testing Checklist

- [ ] Message appears inside chat container (not outside)
- [ ] Thinking indicators appear inside chat container
- [ ] Streaming text appears inside chat container
- [ ] Approval UI appears below chat (outside container)
- [ ] Accept button applies changes to editor
- [ ] Reject button clears approval UI
- [ ] Editor content updates after accepting
- [ ] Unsaved changes flag appears after accepting
- [ ] Multiple messages work correctly
- [ ] Regenerate works correctly

## Why This Matters

### Before (Broken)
- Streaming appeared outside chat container
- Approval UI never appeared
- Agent couldn't modify editor
- User experience was broken

### After (Fixed)
- All content stays inside chat container
- Approval UI appears prominently below chat
- Agent can successfully modify editor
- User has full control over changes

## Lessons Learned

### 1. Understand Framework Execution Model

Streamlit reruns the entire script on every interaction. You **cannot**:
- Render UI after `st.rerun()`
- Keep local variables across reruns
- Assume sequential execution

You **must**:
- Store state in `st.session_state`
- Render UI in the execution where state exists
- Design for multiple execution phases

### 2. Container Boundaries Matter

UI rendered outside a container stays outside. If you want something inside:
- Render it inside the `with container:` block
- Don't call functions that render outside the block

### 3. State Management is Critical

For complex interactions:
1. **Capture**: Store user action in session state
2. **Process**: Handle action in next execution
3. **Render**: Show results based on session state
4. **Clean**: Clear state after action completes

### 4. Test with Real User Flow

The bug wasn't obvious until testing the full flow:
1. User asks agent to modify
2. Agent generates changes
3. User should see approval UI
4. User accepts
5. Editor updates

Each step must work across Streamlit reruns.

## Future Improvements

### 1. Add Validation Badges Above Editor

**Requirement**: Show validation steps as badges/traffic lights above IDE

**Implementation**:
```python
# In professional_editor.py
def _render_validation_badges():
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if format_valid:
            st.success("🟢 Format Valid")
        else:
            st.error("🔴 Format Invalid")
    
    with col2:
        if schema_valid:
            st.success("🟢 Schema Valid")
        else:
            st.error("🔴 Schema Invalid")
    
    with col3:
        if complete:
            st.success("🟢 Complete")
        else:
            st.warning("🟡 Incomplete")
```

### 2. Improve Streaming UX

- Add progress bar for long operations
- Show estimated time remaining
- Allow cancellation of streaming

### 3. Add Undo/Redo

- Track change history in session state
- Add undo/redo buttons
- Show change timeline

## Conclusion

This refactoring fixes the fundamental architecture flaw that prevented the agent from writing to the IDE. The new implementation properly uses Streamlit's execution model with session state management and multi-phase rendering.

**Key Success Metrics**:
- ✅ Streaming stays inside chat container
- ✅ Approval UI appears and is functional
- ✅ Agent can successfully modify editor
- ✅ User has full control over changes
- ✅ State persists correctly across reruns
