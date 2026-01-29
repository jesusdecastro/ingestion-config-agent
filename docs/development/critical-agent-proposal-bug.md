# CRITICAL BUG: Agent Proposals Not Reaching IDE

**Date**: 2026-01-29  
**Severity**: P0 - CRITICAL  
**Status**: ROOT CAUSE IDENTIFIED - FIX IMPLEMENTED

## Problem Statement

El agente **SÍ está llamando** a `_update_editor_content_tool` (confirmado en logs), pero las propuestas **NO llegan al IDE**. El Python bridge muestra:

```
Tool #2: _update_editor_content_tool
✅ **DataContract generado y propuesto al IDE**

INFO: Modified content present: False
INFO: Modification reason present: False
WARNING: Agent completed but no proposal data found
```

## Root Cause Analysis

### Issue 1: Event Structure Mismatch 🔴 **CRITICAL**

**Problem**: El Python bridge estaba buscando eventos con `type: "tool_use"`, pero Strands emite eventos con la estructura `current_tool_use`.

**Evidence from Codebase**:
```python
# src/odcs_agent/interface/components/native_chat.py (línea 408)
if "current_tool_use" in event and event["current_tool_use"].get("name"):
    # Strands usa 'current_tool_use', NO 'type: tool_use'
```

**Our Code (WRONG)**:
```python
if event_type == "tool_use":  # ❌ Nunca se ejecuta
    tool_name = event.get("name", "unknown_tool")
```

**Fix Applied**:
```python
if "current_tool_use" in event:  # ✅ Correcto
    tool_data = event["current_tool_use"]
    tool_name = tool_data.get("name", "unknown_tool")
```

### Issue 2: Tool State Not Captured

**Problem**: Cuando el tool `_update_editor_content_tool` se ejecuta, establece:
```python
self._modified_content = content
self._modification_reason = reason
```

Pero estos valores se yieldan en el evento `complete`:
```python
yield {
    "type": "complete",
    "response": agent_response,
    "modified_content": self._modified_content,  # ✅ Esto está bien
    "modification_reason": self._modification_reason,
}
```

**Sin embargo**, el Python bridge no estaba detectando la llamada al tool, por lo que no sabíamos si el problema era:
1. El tool no se llamaba (❌ FALSO - sí se llama)
2. El tool se llamaba pero no establecía los valores (❌ FALSO - sí los establece)
3. Los eventos no se capturaban correctamente (✅ VERDADERO - este era el problema)

## The Real Issue

El flujo correcto es:

```
1. Agent calls _update_editor_content_tool
   ↓
2. Tool sets self._modified_content and self._modification_reason
   ↓
3. Agent continues processing
   ↓
4. Agent yields complete event with modified_content
   ↓
5. Python bridge extracts modified_content from complete event
   ↓
6. Python bridge creates ProposalData
   ↓
7. Node API forwards proposal
   ↓
8. UI shows ProposalPanel
```

**What was happening**:
- Steps 1-4: ✅ Working correctly
- Step 5: ❌ **FAILING** - Bridge wasn't detecting tool call, so couldn't verify the flow
- Steps 6-8: Never reached

## Fix Implementation

### 1. Correct Event Detection

**File**: `apps/api/python_bridge.py`

```python
# OLD (WRONG)
if event_type == "tool_use":
    tool_name = event.get("name", "unknown_tool")

# NEW (CORRECT)
if "current_tool_use" in event:
    tool_data = event["current_tool_use"]
    tool_name = tool_data.get("name", "unknown_tool")
    
    # Special logging for update_editor_content_tool
    if tool_name == "_update_editor_content_tool":
        logger.info("Update editor content tool called!")
```

### 2. Enhanced Logging

Added comprehensive logging to track the entire flow:
```python
logger.debug(f"Event received: {event.keys()}")
logger.info(f"Agent called tool: {tool_name}")
logger.info(f"Modified content present: {modified_content is not None}")
logger.info(f"Modification reason present: {modification_reason is not None}")
logger.warning(f"Agent state - modified_content: {agent._modified_content is not None}")
```

### 3. UI Fixes

**File**: `apps/web/src/pages/EditorPage.tsx`
- Changed `h-full` to `h-screen` with `overflow-hidden`
- Added `flex-shrink-0` to header and banner
- Ensured main content uses `flex-1` with `min-h-0` and `overflow-hidden`

**File**: `apps/web/src/components/ChatPanel.tsx`
- Removed `maxHeight` style (let flexbox handle it)
- Changed `max-w-[85%]` to `max-w-[80%]` for better wrapping
- Added `min-w-0` to message containers
- Added `break-words` class to message bubbles

**File**: `apps/web/src/styles/index.css`
- Added `word-wrap: break-word` and `overflow-wrap: break-word` to all markdown elements
- Added `max-width: 100%` to prevent overflow
- Special handling for `pre code` to allow horizontal scroll

## Testing Plan

### Test 1: Verify Tool Detection
```
User: "Genera un ODCS de ejemplo"

Expected Logs:
✅ INFO: Agent called tool: _validate_datacontract_tool
✅ INFO: Agent called tool: _update_editor_content_tool
✅ INFO: Update editor content tool called!
✅ INFO: Modified content present: True
✅ INFO: Proposal created - content length: XXX
```

### Test 2: Verify UI Receives Proposal
```
Expected:
1. ProposalPanel modal appears
2. Diff viewer shows generated ODCS
3. Accept button is clickable
4. Clicking Accept updates editor
```

### Test 3: Verify No Scroll Issues
```
Expected:
1. EditorPage doesn't scroll
2. Only ChatPanel messages scroll
3. Message bubbles don't overflow
4. Long text wraps correctly
```

## Why This Happened

### Strands Documentation Gap
The Strands framework documentation doesn't clearly specify the event structure. We assumed standard event types like `type: "tool_use"`, but Strands uses `current_tool_use` in the event object.

### Insufficient Logging
Without detailed logging, we couldn't see that:
1. The tool WAS being called
2. The values WERE being set
3. The events WEREN'T being captured

### Event Structure Assumptions
We assumed Strands would follow a standard event pattern, but it has its own structure that we needed to discover by reading the Streamlit interface code.

## Lessons Learned

1. **Always log event structure** when working with streaming APIs
2. **Read existing code** that uses the same framework (native_chat.py had the answer)
3. **Don't assume event structures** - verify with actual event inspection
4. **Add comprehensive logging** early in development

## Success Criteria

- [ ] Tool calls are detected and logged
- [ ] Modified content is extracted from complete event
- [ ] Proposals are created successfully
- [ ] ProposalPanel appears in UI
- [ ] Accept button works
- [ ] Editor updates with new content
- [ ] No scroll issues in EditorPage
- [ ] Message bubbles wrap correctly

## Next Steps

1. **Restart services** to apply Python bridge fix
2. **Test with "Genera un ODCS"** command
3. **Verify logs** show tool detection
4. **Verify UI** shows ProposalPanel
5. **Test Accept flow** end-to-end

## Files Modified

1. `apps/api/python_bridge.py` - Fixed event detection
2. `apps/web/src/pages/EditorPage.tsx` - Fixed scroll behavior
3. `apps/web/src/components/ChatPanel.tsx` - Fixed message wrapping
4. `apps/web/src/styles/index.css` - Added word-wrap styles

---

**Status**: Fix implemented, ready for testing  
**Estimated fix time**: 30 minutes  
**Risk**: Low - targeted fixes, no breaking changes
