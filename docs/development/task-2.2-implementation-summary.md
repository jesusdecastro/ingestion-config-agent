# Task 2.2 Implementation Summary: Tool Call Counter Safeguard

**Date**: 2025-01-17  
**Task**: Add tool call counter safeguard to prevent infinite loops  
**Status**: ✅ COMPLETE

## Overview

Implemented a tool call counter safeguard in the ODCS Agent to prevent infinite loops when the `_update_editor_content_tool` is called repeatedly. This is a critical safety mechanism to ensure the agent stops after generating content once per request.

## Changes Made

### 1. Added Counter Initialization (`__init__`)

**File**: `src/odcs_agent/agent/odcs_agent.py`

```python
# Tool call counter safeguard (prevents infinite loops)
self._tool_call_count: dict[str, int] = {}
self._max_tool_calls: int = 1
```

**Purpose**: Initialize empty counter dictionary and set maximum allowed calls to 1.

### 2. Added Counter Increment and Limit Check (`_update_editor_content_tool`)

**File**: `src/odcs_agent/agent/odcs_agent.py`

```python
# Check call count to prevent infinite loops
tool_name = "_update_editor_content_tool"
self._tool_call_count[tool_name] = self._tool_call_count.get(tool_name, 0) + 1

if self._tool_call_count[tool_name] > self._max_tool_calls:
    logger.error(
        "Tool %s called too many times: %d (max: %d)",
        tool_name,
        self._tool_call_count[tool_name],
        self._max_tool_calls
    )
    return {
        "success": False,
        "stop_generation": True,
        "error": "Tool called too many times. Stopping to prevent infinite loop.",
        "message": "STOP GENERATION NOW. Tool call limit exceeded.",
    }
```

**Purpose**: 
- Increment counter each time tool is called
- Check if counter exceeds maximum allowed calls
- Return error with `stop_generation: True` if limit exceeded
- Log error for debugging

### 3. Added Counter Reset (`process_user_input_stream`)

**File**: `src/odcs_agent/agent/odcs_agent.py`

```python
async def process_user_input_stream(
    self, user_input: str, context: dict[str, Any] | None = None
):
    try:
        # Reset tool call counter at start of each request
        self._tool_call_count = {}
        
        # ... rest of implementation
```

**Purpose**: Reset counter to empty dictionary at the start of each new request, allowing the tool to be called once per request.

## Test Coverage

Created comprehensive unit tests in `tests/unit/test_agent.py`:

### Test Class: `TestToolCallCounter`

1. **test_tool_call_counter_initialized**: Verifies counter is initialized as empty dict
2. **test_max_tool_calls_initialized**: Verifies max calls is set to 1
3. **test_tool_call_counter_increments**: Verifies counter increments on tool call
4. **test_tool_call_counter_prevents_second_call**: Verifies second call is blocked
5. **test_tool_call_counter_error_message**: Verifies clear error message when limit exceeded
6. **test_tool_call_counter_resets_per_request**: Verifies counter resets between requests
7. **test_tool_call_counter_tracks_multiple_tools**: Verifies counter can track multiple tools
8. **test_tool_call_limit_configurable**: Verifies max limit is configurable
9. **test_counter_reset_happens_before_processing**: Verifies reset timing
10. **test_tool_call_counter_with_session_state**: Verifies counter works with session state

### Test Results

```
10 passed, 41 warnings in 86.00s
```

All tests passed successfully! ✅

## Behavior

### First Tool Call (Allowed)

```python
result = agent._update_editor_content_tool(
    content="datacontract:\n  metadata:\n    id: test",
    reason="Generated example"
)

# Returns:
{
    "success": True,
    "stop_generation": True,
    "message": "Content prepared for user review. STOP GENERATION NOW.",
    "content_length": 42
}

# Counter state:
agent._tool_call_count = {"_update_editor_content_tool": 1}
```

### Second Tool Call (Blocked)

```python
result = agent._update_editor_content_tool(
    content="another contract",
    reason="Second attempt"
)

# Returns:
{
    "success": False,
    "stop_generation": True,
    "error": "Tool called too many times. Stopping to prevent infinite loop.",
    "message": "STOP GENERATION NOW. Tool call limit exceeded."
}

# Counter state:
agent._tool_call_count = {"_update_editor_content_tool": 2}
```

### Next Request (Counter Reset)

```python
# New request starts
async for event in agent.process_user_input_stream("New request", {}):
    pass

# Counter is reset:
agent._tool_call_count = {}

# Tool can be called once again
```

## Integration with Existing Features

### Works with Task 2.1 (stop_generation flag)

The counter safeguard complements the `stop_generation` flag:
- **stop_generation flag**: Tells agent to stop after successful tool call
- **Counter safeguard**: Prevents tool from being called again if agent ignores flag

### Works with Task 1.1 & 1.2 (proposal_data)

The counter doesn't interfere with proposal data capture:
- Counter increments before content is stored
- Content is still captured and yielded in `proposal_data`
- Error response also includes `stop_generation: True`

## Error Handling

### Clear Error Messages

When limit is exceeded:
- **Error field**: "Tool called too many times. Stopping to prevent infinite loop."
- **Message field**: "STOP GENERATION NOW. Tool call limit exceeded."
- **stop_generation**: `True` (signals agent to stop)
- **success**: `False` (indicates failure)

### Logging

```python
logger.error(
    "Tool %s called too many times: %d (max: %d)",
    tool_name,
    self._tool_call_count[tool_name],
    self._max_tool_calls
)
```

Logs include:
- Tool name
- Current call count
- Maximum allowed calls

## Configuration

The maximum call limit is configurable:

```python
# Default: 1 call per request
agent._max_tool_calls = 1

# Can be increased for testing or special cases
agent._max_tool_calls = 3
```

## Benefits

1. **Prevents Infinite Loops**: Hard limit on tool calls per request
2. **Clear Error Messages**: Easy to debug when limit is hit
3. **Configurable**: Can adjust limit if needed
4. **Per-Request Reset**: Each request gets a fresh counter
5. **Multi-Tool Support**: Can track multiple different tools
6. **Logging**: Errors are logged for monitoring

## Next Steps

- ✅ Task 2.2 complete
- ⏭️ Task 2.3: Update system prompt with STOP instruction
- ⏭️ Task 3.1-3.4: Write property tests and integration tests
- ⏭️ Task 4.1-4.2: Add monitoring and update documentation

## Related Files

- **Implementation**: `src/odcs_agent/agent/odcs_agent.py`
- **Tests**: `tests/unit/test_agent.py`
- **Design**: `.kiro/specs/agent-proposal-infinite-loop-fix/design.md`
- **Requirements**: `.kiro/specs/agent-proposal-infinite-loop-fix/requirements.md`

## Verification

To verify the implementation:

```powershell
# Run unit tests
python -m pytest tests/unit/test_agent.py::TestToolCallCounter -v

# Expected: 10 passed
```

## Notes

- Counter is reset at the **start** of `process_user_input_stream`, not at the end
- This ensures counter is always clean before processing begins
- Error response includes `stop_generation: True` to signal agent to stop
- Counter tracks calls by tool name, allowing future expansion to other tools
