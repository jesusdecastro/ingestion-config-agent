# Agent Proposal Infinite Loop Fix - Design

## Overview

This design addresses the critical bug where the agent enters an infinite loop calling `_update_editor_content_tool` and proposals don't reach the IDE. The solution involves fixing event structure, content passing, and loop prevention.

## Architecture

### Current Flow (BROKEN)

```
User: "Genera un ODCS de ejemplo"
    ↓
Agent: Calls _update_editor_content_tool
    ↓
Tool: Sets self._modified_content = "YAML content"
    ↓
Agent: Yields event with modified_content
    ↓
Agent: Resets self._modified_content = None
    ↓
Bridge: Receives event with modified_content: True (boolean!)
    ↓
Bridge: Tries event.get("modified_content") → None
    ↓
Bridge: Tries agent._modified_content → None (already reset!)
    ↓
Bridge: No proposal created ❌
    ↓
Agent: Thinks task incomplete, calls tool again → LOOP ∞
```

### Proposed Flow (FIXED)

```
User: "Genera un ODCS de ejemplo"
    ↓
Agent: Calls _update_editor_content_tool (ONCE)
    ↓
Tool: Returns {"success": True, "stop_generation": True}
    ↓
Agent: Sees stop_generation flag, stops immediately
    ↓
Agent: Yields event with actual content string
    ↓
Bridge: Receives event with modified_content: "YAML string"
    ↓
Bridge: Creates proposal with actual content ✅
    ↓
UI: Shows ProposalPanel modal ✅
```

## Solution Components

### 1. Fix Event Structure

**Problem:** Event has `modified_content: True` instead of actual content.

**Solution:** Store content in a separate field that Strands won't transform.

```python
# src/odcs_agent/agent/odcs_agent.py

async def process_user_input_stream(self, user_input: str, context: dict[str, Any] | None = None):
    # ... existing code ...
    
    # Store content in a field Strands won't touch
    proposal_data = None
    
    async for event in self.agent.stream_async(user_input, context=agent_context):
        yield event
        
        # Check if tool was called
        if "current_tool_use" in event:
            tool_data = event["current_tool_use"]
            if tool_data.get("name") == "_update_editor_content_tool":
                # Capture content immediately before it's reset
                proposal_data = {
                    "content": self._modified_content,
                    "reason": self._modification_reason
                }
    
    # Yield complete event with captured data
    yield {
        "type": "complete",
        "response": agent_response,
        "proposal_data": proposal_data  # New field with actual content
    }
```

### 2. Fix Infinite Loop

**Problem:** Agent keeps calling tool because it thinks task is incomplete.

**Solution:** Add a "stop_generation" flag that tells the agent to stop.

```python
# src/odcs_agent/agent/odcs_agent.py

@tool
def _update_editor_content_tool(self, content: str, reason: str) -> dict[str, Any]:
    """
    Proposes changes to the ODCS editor content for user approval.
    
    CRITICAL: This tool should only be called ONCE per user request.
    After calling this tool, you MUST stop generation immediately.
    """
    try:
        # Store content
        self._modified_content = content
        self._modification_reason = reason
        
        # Set flag to stop generation
        self._stop_generation = True
        
        return {
            "success": True,
            "stop_generation": True,  # Signal to stop
            "message": "Content prepared for user review. STOP GENERATION NOW.",
            "content_length": len(content)
        }
    except Exception as e:
        logger.error("Editor update error: %s", e)
        return {
            "success": False,
            "error": str(e)
        }
```

### 3. Update System Prompt

**Problem:** Prompt doesn't clearly tell agent to stop after calling tool.

**Solution:** Add explicit STOP instruction.

```python
# src/odcs_agent/agent/professional_prompts.py

def get_professional_system_prompt(language: str = "en") -> str:
    return f"""
    ... existing prompt ...
    
    ## CRITICAL: ODCS CREATION WORKFLOW (MANDATORY)
    
    When the user asks you to generate, create, or modify an ODCS DataContract:
    
    1. **Generate the complete ODCS YAML/JSON content**
    2. **Call update_editor_content tool with the content** (ONCE ONLY)
    3. **STOP GENERATION IMMEDIATELY** - Do not continue after calling the tool
    4. **Tell the user**: "Review the proposed changes and click Accept to apply them."
    
    ⚠️ CRITICAL RULES:
    - Call update_editor_content tool EXACTLY ONCE per request
    - After calling the tool, STOP GENERATION - do not generate more text
    - Do not call the tool multiple times
    - Do not continue thinking after the tool returns success
    - The tool return value "stop_generation: True" means STOP NOW
    
    ... rest of prompt ...
    """
```

### 4. Update Python Bridge

**Problem:** Bridge looks for content in wrong place.

**Solution:** Read from new `proposal_data` field.

```python
# apps/api/python_bridge.py

@app.post("/agent/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    try:
        full_response = ""
        proposal = None
        
        async for event in agent.process_user_input_stream(request.message, context):
            logger.debug(f"Event type: {event.get('type')}")
            
            # Check for complete event
            if event.get("type") == "complete":
                logger.info("Received complete event from agent")
                
                # Extract response
                agent_response = event.get("response")
                if agent_response:
                    full_response = agent_response.message
                
                # CRITICAL FIX: Read from proposal_data field
                proposal_data = event.get("proposal_data")
                if proposal_data:
                    content = proposal_data.get("content")
                    reason = proposal_data.get("reason")
                    
                    if content and reason:
                        proposal = ProposalData(
                            newContent=content,
                            reason=reason,
                            originalContent=request.context or ""
                        )
                        logger.info(f"✅ PROPOSAL CREATED - length: {len(content)}")
                    else:
                        logger.warning("proposal_data exists but content/reason missing")
                else:
                    logger.warning("No proposal_data in complete event")
        
        return ChatResponse(response=full_response, proposal=proposal)
    
    except Exception as e:
        logger.error(f"Chat error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))
```

### 5. Add Safeguards

**Problem:** No protection against infinite loops.

**Solution:** Add call counter and timeout.

```python
# src/odcs_agent/agent/odcs_agent.py

class ODCSAgent:
    def __init__(self, ...):
        # ... existing code ...
        self._tool_call_count = {}  # Track tool calls
        self._max_tool_calls = 1  # Maximum calls per tool per request
    
    @tool
    def _update_editor_content_tool(self, content: str, reason: str) -> dict[str, Any]:
        # Check call count
        tool_name = "_update_editor_content_tool"
        self._tool_call_count[tool_name] = self._tool_call_count.get(tool_name, 0) + 1
        
        if self._tool_call_count[tool_name] > self._max_tool_calls:
            logger.error(f"Tool {tool_name} called too many times: {self._tool_call_count[tool_name]}")
            return {
                "success": False,
                "error": "Tool called too many times. Stopping to prevent infinite loop.",
                "stop_generation": True
            }
        
        # ... rest of tool implementation ...
    
    async def process_user_input_stream(self, ...):
        # Reset call counter at start of request
        self._tool_call_count = {}
        
        # ... rest of implementation ...
```

## Data Models

### ProposalData (Python Bridge)

```python
class ProposalData(BaseModel):
    """Proposal data sent to UI."""
    newContent: str  # Complete YAML/JSON content
    reason: str  # Explanation of changes
    originalContent: str  # Original content for diff
```

### Event Structure (Agent → Bridge)

```python
{
    "type": "complete",
    "response": {
        "message": "Generated ODCS contract...",
        "suggestions": [...],
        "next_steps": [...]
    },
    "proposal_data": {  # NEW FIELD
        "content": "datacontract:\n  metadata:\n    ...",  # Actual YAML string
        "reason": "Generated example ODCS DataContract for inventory management"
    }
}
```

## Implementation Plan

### Phase 1: Fix Event Structure (Priority: P0)
1. Add `proposal_data` field to complete event
2. Capture content before it's reset
3. Update bridge to read from `proposal_data`

### Phase 2: Fix Infinite Loop (Priority: P0)
1. Add `stop_generation` flag to tool return
2. Update system prompt with STOP instruction
3. Add call counter safeguard

### Phase 3: Testing (Priority: P0)
1. Manual test with "Genera un ODCS de ejemplo"
2. Verify exactly 1 tool call
3. Verify ProposalPanel appears
4. Verify Accept button works

### Phase 4: Monitoring (Priority: P1)
1. Add metrics for tool call counts
2. Add alerts for infinite loops
3. Add performance tracking

## Correctness Properties

### Property 1: Single Tool Call
**Validates: Requirements US-2**

```python
@given(user_input=st.text(min_size=10))
def test_single_tool_call(user_input):
    """Agent calls update_editor_content_tool at most once per request."""
    agent = create_odcs_agent()
    tool_calls = []
    
    async for event in agent.process_user_input_stream(user_input, {}):
        if "current_tool_use" in event:
            tool_name = event["current_tool_use"].get("name")
            if tool_name == "_update_editor_content_tool":
                tool_calls.append(tool_name)
    
    assert len(tool_calls) <= 1, f"Tool called {len(tool_calls)} times"
```

### Property 2: Content Preservation
**Validates: Requirements US-3**

```python
@given(content=st.text(min_size=100), reason=st.text(min_size=10))
def test_content_preservation(content, reason):
    """Content passed to tool is preserved in event."""
    agent = create_odcs_agent()
    
    # Call tool
    result = agent._update_editor_content_tool(content, reason)
    assert result["success"] is True
    
    # Check event has actual content
    async for event in agent.process_user_input_stream("test", {}):
        if event.get("type") == "complete":
            proposal_data = event.get("proposal_data")
            assert proposal_data is not None
            assert proposal_data["content"] == content
            assert proposal_data["reason"] == reason
```

### Property 3: No Infinite Loops
**Validates: Requirements US-2**

```python
@given(user_input=st.text(min_size=10))
@settings(max_examples=50, deadline=timedelta(seconds=30))
def test_no_infinite_loops(user_input):
    """Agent completes within 30 seconds."""
    agent = create_odcs_agent()
    start_time = time.time()
    
    event_count = 0
    async for event in agent.process_user_input_stream(user_input, {}):
        event_count += 1
        if event.get("type") == "complete":
            break
        
        # Safeguard: max 1000 events
        assert event_count < 1000, "Too many events - possible infinite loop"
    
    duration = time.time() - start_time
    assert duration < 30, f"Took {duration}s - possible infinite loop"
```

## Testing Strategy

### Unit Tests
- Test tool call counter
- Test event structure
- Test content capture
- Test stop_generation flag

### Integration Tests
- Test full agent → bridge → UI flow
- Test proposal creation
- Test Accept/Reject buttons

### Property Tests
- Test single tool call property
- Test content preservation property
- Test no infinite loops property

## Rollback Plan

If the fix causes issues:

1. **Immediate Rollback**: Revert to previous version
2. **Fallback Mode**: Disable agent proposals, use manual entry only
3. **Debug Mode**: Add extensive logging to identify issue
4. **Gradual Rollout**: Test with single user first

## Monitoring

### Metrics to Track
- Tool call count per request
- Request duration
- Proposal creation success rate
- Infinite loop incidents

### Alerts
- Alert if tool called > 2 times
- Alert if request takes > 30 seconds
- Alert if proposal creation fails

## Security Considerations

- Validate content length (max 100KB)
- Sanitize YAML/JSON before sending to UI
- Rate limit agent requests (max 10/minute)

## Performance Considerations

- Event streaming should be < 10ms per event
- Total request should complete in < 10 seconds
- Memory usage should stay < 100MB per request

## Documentation Updates

- Update README with new event structure
- Update API docs with proposal_data field
- Add troubleshooting guide for infinite loops

## Success Metrics

- ✅ 100% of proposals reach UI
- ✅ 0 infinite loop incidents
- ✅ < 10 second response time
- ✅ 100% test coverage for critical paths
