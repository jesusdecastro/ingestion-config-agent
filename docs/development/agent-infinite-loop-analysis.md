# Agent Infinite Loop - Deep Analysis

**Date**: 2026-01-29  
**Status**: RESEARCH COMPLETE - Solution Identified

## Problem Statement

The agent calls `_update_editor_content_tool` 200+ times with **empty content** instead of calling it once with actual ODCS contract content.

## Research Findings

### 1. How Strands Agents Work

Based on [Strands documentation](https://strandsagents.com/latest/documentation/docs/user-guide/concepts/interrupts/) and [AWS blog](https://aws.amazon.com/blogs/opensource/using-strands-agents-with-claude-4-interleaved-thinking/):

**Agentic Loop Behavior**:
- Strands manages an **event loop** around model calls
- Loop continues until model returns `stop_reason != "tool_use"`
- Tool return values **DO NOT stop the loop** - they're just added to conversation history
- The **model decides** when to stop, not the tool

**Stop Reasons** (from Bedrock/Claude):
- `end_turn`: Normal completion (agent finished)
- `tool_use`: Model wants to call a tool (loop continues)
- `max_tokens`: Token limit reached
- `stop_sequence`: Stop sequence encountered
- `interrupt`: Human-in-the-loop interrupt raised

### 2. The ONLY Way to Stop the Loop

From Strands documentation, there are **only 2 ways** to stop the agentic loop:

#### Option 1: Interrupts (Human-in-the-Loop)

```python
from strands.hooks import BeforeToolCallEvent

class ApprovalHook(HookProvider):
    def approve(self, event: BeforeToolCallEvent) -> None:
        if event.tool_use["name"] == "_update_editor_content_tool":
            # This STOPS the loop and returns control to user
            approval = event.interrupt("approval-needed", reason={"content": "..."})
            
            # User must respond to resume
            if approval.lower() != "y":
                event.cancel_tool = "User rejected changes"
```

**How it works**:
1. Hook intercepts tool call BEFORE execution
2. `event.interrupt()` **stops the agent loop immediately**
3. Returns `AgentResult` with `stop_reason="interrupt"`
4. User reviews and responds
5. Agent resumes from interruption point

#### Option 2: Cancel Tool (Prevent Execution)

```python
class ValidationHook(HookProvider):
    def validate(self, event: BeforeToolCallEvent) -> None:
        if event.tool_use["name"] == "_update_editor_content_tool":
            content = event.tool_use["input"].get("content", "")
            
            # Validate BEFORE tool executes
            if not content or not content.strip():
                # This prevents tool execution and adds error to conversation
                event.cancel_tool = "Content cannot be empty"
```

**How it works**:
1. Hook intercepts tool call BEFORE execution
2. `event.cancel_tool = "message"` prevents tool from running
3. Error message added to conversation history
4. **Loop continues** - model sees error and can try again or stop

### 3. Why Our Current Approach Fails

**What we're doing**:
```python
@tool
def _update_editor_content_tool(self, content: str, reason: str) -> dict[str, Any]:
    # Validate inside tool
    if not content:
        return {"success": False, "error": "Empty content"}
    
    # Store content
    self._modified_content = content
    return {"success": True, "stop_generation": True}  # ❌ IGNORED
```

**Why it fails**:
1. ✅ Tool executes and returns
2. ❌ Return value added to conversation history
3. ❌ `stop_generation` flag is **completely ignored** by Strands
4. ❌ Loop continues because `stop_reason` is still `"tool_use"`
5. ❌ Model calls tool again (with empty content)
6. ❌ Infinite loop

### 4. Root Cause: Empty Content

**Why is the agent passing empty content?**

Looking at the logs:
```
Tool called: _update_editor_content_tool (call #1)
content_length=0, reason_length=0
```

The model is calling the tool but not providing actual ODCS contract content. Possible reasons:

1. **System prompt unclear**: Agent doesn't understand it should generate ODCS YAML/JSON
2. **Tool description vague**: Tool spec doesn't clearly describe expected content format
3. **Context missing**: Agent doesn't have enough information about ODCS structure
4. **Model behavior**: Claude may be "testing" the tool before generating content

## The Correct Solution

### Approach: Use BeforeToolCallEvent Hook

This is the **ONLY** way to stop the loop in Strands:

```python
from strands.hooks import BeforeToolCallEvent, HookProvider, HookRegistry

class EditorUpdateHook(HookProvider):
    """Hook to handle editor content updates with user approval."""
    
    def register_hooks(self, registry: HookRegistry, **kwargs) -> None:
        registry.add_callback(BeforeToolCallEvent, self.handle_editor_update)
    
    def handle_editor_update(self, event: BeforeToolCallEvent) -> None:
        """Intercept editor update tool calls for validation and approval."""
        
        # Only handle our specific tool
        if event.tool_use["name"] != "_update_editor_content_tool":
            return
        
        # Extract content from tool input
        content = event.tool_use["input"].get("content", "")
        reason = event.tool_use["input"].get("reason", "")
        
        # VALIDATION: Reject empty content
        if not content or not content.strip():
            logger.error("Tool called with empty content - cancelling")
            event.cancel_tool = "Content cannot be empty. Please generate actual ODCS contract content."
            return
        
        if not reason or not reason.strip():
            logger.error("Tool called with empty reason - cancelling")
            event.cancel_tool = "Reason cannot be empty. Please explain what changes you made."
            return
        
        # INTERRUPT: Stop loop and request user approval
        logger.info("Content generated - requesting user approval")
        approval = event.interrupt(
            "editor-update-approval",
            reason={
                "content": content,
                "reason": reason,
                "content_length": len(content)
            }
        )
        
        # User responded - check approval
        if approval.lower() != "accept":
            event.cancel_tool = "User rejected the proposed changes"
            logger.info("User rejected changes")
        else:
            logger.info("User accepted changes - tool will execute")
            # Tool will execute normally and store content
```

### How This Works

1. **Before tool executes**: Hook intercepts the call
2. **Validation**: Check content is not empty
   - If empty: `cancel_tool` prevents execution, loop continues
   - Model sees error and can try again or give up
3. **Interrupt**: If content valid, **stop the loop**
   - `event.interrupt()` stops agent immediately
   - Returns control to user with `stop_reason="interrupt"`
4. **User approval**: User reviews content in UI
   - Accept: Resume agent, tool executes, stores content
   - Reject: Resume agent with rejection, tool cancelled
5. **Loop ends**: After interrupt resolution, agent completes

### Integration with React IDE

**Python Bridge** (`apps/api/python_bridge.py`):
```python
@app.post("/agent/chat")
async def chat(request: ChatRequest):
    # Check if result has interrupts
    result = agent(request.message, context=context)
    
    if result.stop_reason == "interrupt":
        # Extract proposal from interrupt reason
        interrupt = result.interrupts[0]
        proposal_data = interrupt.reason
        
        return ChatResponse(
            response=result.message,
            proposal=ProposalData(
                newContent=proposal_data["content"],
                reason=proposal_data["reason"],
                originalContent=request.context or ""
            )
        )
    
    # Normal response
    return ChatResponse(response=str(result))
```

**Resume after approval**:
```python
# User clicked Accept/Reject
@app.post("/agent/resume")
async def resume(request: ResumeRequest):
    # Resume agent with interrupt response
    responses = [{
        "interruptResponse": {
            "interruptId": request.interruptId,
            "response": "accept" if request.approved else "reject"
        }
    }]
    
    result = agent(responses)
    return ChatResponse(response=str(result))
```

## Implementation Plan

### Phase 1: Add Hook System

1. **Create hook class** in `src/odcs_agent/agent/hooks.py`:
   ```python
   class EditorUpdateHook(HookProvider):
       # Implementation above
   ```

2. **Register hook** in `ODCSAgent.__init__`:
   ```python
   self.agent = Agent(
       model=model,
       tools=[...],
       hooks=[EditorUpdateHook()],  # Add hook
       system_prompt=self._get_system_prompt(),
   )
   ```

3. **Update tool** to remove validation (hook handles it):
   ```python
   @tool
   def _update_editor_content_tool(self, content: str, reason: str) -> dict[str, Any]:
       # No validation needed - hook handles it
       self._modified_content = content
       self._modification_reason = reason
       return {"success": True, "message": "Content stored"}
   ```

### Phase 2: Update Python Bridge

1. **Handle interrupts** in `/agent/chat` endpoint
2. **Add resume endpoint** for user responses
3. **Update streaming** to detect interrupts

### Phase 3: Update React Frontend

1. **Detect interrupt responses** from API
2. **Show approval UI** when interrupt received
3. **Send resume request** with user decision

### Phase 4: Improve System Prompt

Even with hooks, we need to fix why agent generates empty content:

```python
def _get_system_prompt(self) -> str:
    return """You are an ODCS DataContract expert assistant.

When the user asks you to create or modify a DataContract, you MUST:

1. Generate the COMPLETE ODCS contract in YAML format
2. Include ALL required sections: metadata, scheduling, technical_ingestion, functional_ingestion
3. Use the _update_editor_content_tool with the FULL contract content
4. Provide a clear reason explaining what you generated

EXAMPLE of calling the tool:
```
_update_editor_content_tool(
    content='''
metadata:
  api_version: "1.0.0"
  kind: "DataContract"
  id: "customer_data_pipeline"
  version: "1.0.0"
  ...
''',
    reason="Created initial ODCS contract for customer data pipeline"
)
```

CRITICAL: Never call _update_editor_content_tool with empty content!
"""
```

## Testing Plan

### Test 1: Empty Content Rejection

```python
# Agent tries to call tool with empty content
# Expected: Hook cancels tool, error added to conversation
# Expected: Loop continues, model tries again or gives up
```

### Test 2: Valid Content with Interrupt

```python
# Agent calls tool with valid ODCS content
# Expected: Hook triggers interrupt, loop stops
# Expected: User sees approval UI
# Expected: User accepts, tool executes, content stored
```

### Test 3: User Rejection

```python
# Agent generates content, user rejects
# Expected: Tool cancelled, agent continues
# Expected: Agent can try again with different content
```

## Success Criteria

- ✅ Tool called maximum 1 time per request (with valid content)
- ✅ Empty content calls are rejected before tool execution
- ✅ Agent loop stops when valid content generated
- ✅ User can approve/reject proposed changes
- ✅ No infinite loops under any circumstances

## References

- [Strands Interrupts Documentation](https://strandsagents.com/latest/documentation/docs/user-guide/concepts/interrupts/)
- [Strands Hooks API](https://strandsagents.com/latest/documentation/docs/api-reference/python/hooks/events/)
- [AWS Strands Blog](https://aws.amazon.com/blogs/opensource/using-strands-agents-with-claude-4-interleaved-thinking/)
- [BeforeToolCallEvent API](https://strandsagents.com/latest/documentation/docs/api-reference/python/hooks/events/)

## Next Steps

1. ✅ Research complete - solution identified
2. ⏳ Implement EditorUpdateHook class
3. ⏳ Update ODCSAgent to register hook
4. ⏳ Update Python bridge for interrupt handling
5. ⏳ Update React frontend for approval UI
6. ⏳ Test with actual agent requests
7. ⏳ Document final solution

**Status**: Ready for implementation
