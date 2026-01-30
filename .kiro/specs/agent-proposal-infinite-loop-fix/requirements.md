# Agent Proposal Infinite Loop Fix - Requirements

## Problem Statement

The ODCS Agent is calling `_update_editor_content_tool` infinitely (70+ times) and proposals are not reaching the IDE, despite the event structure showing `modified_content: True`.

## Root Cause Analysis

### Issue 1: Agent Resets Content Before Bridge Reads It

```python
# src/odcs_agent/agent/odcs_agent.py (line 714)
yield {
    "type": "complete",
    "response": agent_response,
    "modified_content": self._modified_content,  # ✅ Yields content
    "modification_reason": self._modification_reason,
}

# Reset modified content
self._modified_content = None  # ❌ RESETS IMMEDIATELY
self._modification_reason = None
```

The agent yields the content in the event, then immediately resets it. The Python bridge tries to read from the event, but the event dictionary has `modified_content: True` (boolean) instead of the actual content string.

### Issue 2: Event Structure Mismatch

```python
# What the agent yields:
{
    "type": "complete",
    "response": AgentResponse(...),
    "modified_content": "actual YAML content here",  # String
    "modification_reason": "Generated example"
}

# What the bridge receives:
{
    "type": "complete",
    "response": {...},
    "modified_content": True,  # Boolean! Not the content!
    "modification_reason": True
}
```

The event structure is being transformed somewhere between the agent and the bridge, converting the actual content to a boolean.

### Issue 3: Infinite Loop

The agent keeps calling `_update_editor_content_tool` because:
1. Tool sets `self._modified_content` 
2. Agent yields event with content
3. Agent resets `self._modified_content = None`
4. System prompt still says "generate ODCS"
5. Agent thinks it hasn't completed the task yet
6. Agent calls tool again → LOOP

## User Stories

### US-1: Agent Proposals Reach IDE
**As a** user  
**I want** agent-generated ODCS contracts to appear in the ProposalPanel  
**So that** I can review and accept/reject changes

**Acceptance Criteria:**
- Agent calls `_update_editor_content_tool` exactly ONCE per request
- Python bridge receives the actual YAML/JSON content (not boolean)
- ProposalPanel modal appears with diff viewer
- Accept button applies changes to editor
- Reject button dismisses modal

### US-2: No Infinite Loops
**As a** developer  
**I want** the agent to stop after generating content  
**So that** it doesn't waste tokens and time

**Acceptance Criteria:**
- Agent calls `_update_editor_content_tool` maximum 1 time
- Agent stops streaming after yielding complete event
- No repeated tool calls in logs
- Response completes in < 10 seconds

### US-3: Proper Event Structure
**As a** Python bridge  
**I want** to receive the actual content in the event  
**So that** I can create proposals correctly

**Acceptance Criteria:**
- Event contains `modified_content` as string (not boolean)
- Event contains `modification_reason` as string (not boolean)
- Content is valid YAML/JSON
- Content length > 0

## Technical Requirements

### TR-1: Fix Event Yielding
- Agent must yield the actual content string in the event
- Event structure must match what the bridge expects
- No transformation should occur between agent and bridge

### TR-2: Fix Content Reset Timing
- Agent should NOT reset `_modified_content` until after bridge reads it
- OR: Bridge should read from event BEFORE agent resets
- OR: Use a different mechanism to pass content

### TR-3: Fix Infinite Loop
- Agent should recognize when task is complete
- System prompt should not trigger repeated tool calls
- Tool should return a clear "success" signal

### TR-4: Add Safeguards
- Maximum 1 call to `_update_editor_content_tool` per request
- Timeout after 30 seconds
- Clear error messages if proposal fails

## Out of Scope

- Changing the Strands framework internals
- Modifying the WebSocket protocol
- Redesigning the entire agent architecture

## Success Criteria

1. ✅ Agent generates ODCS contract on first request
2. ✅ Agent calls `_update_editor_content_tool` exactly once
3. ✅ Python bridge receives actual content (not boolean)
4. ✅ ProposalPanel modal appears in UI
5. ✅ Accept button works correctly
6. ✅ No infinite loops in logs
7. ✅ Response completes in < 10 seconds

## Testing Strategy

### Manual Testing
1. Start services with `.\start-react-ide.ps1`
2. Open IDE at http://localhost:5173
3. Type: "Genera un ODCS de ejemplo"
4. Verify logs show exactly 1 tool call
5. Verify ProposalPanel appears
6. Verify Accept button works

### Automated Testing
- Unit test for event structure
- Integration test for proposal flow
- Property test for no infinite loops

## Dependencies

- Python bridge (`apps/api/python_bridge.py`)
- ODCS Agent (`src/odcs_agent/agent/odcs_agent.py`)
- Strands framework (external)

## Risks

1. **Strands Framework Limitation**: If Strands transforms events, we may need a workaround
2. **Async Timing**: Race condition between agent reset and bridge read
3. **System Prompt**: Prompt may need adjustment to prevent loops

## Notes

- This is a P0 CRITICAL bug blocking all agent functionality
- User is waiting for fix to continue development
- Must be fixed before any other features
