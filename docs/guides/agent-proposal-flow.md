# Agent Proposal Flow Guide

## Overview

The ODCS Agent generates proposals for DataContract modifications. This guide explains how the proposal flow works from agent generation through UI acceptance/rejection.

## Architecture

```
User Input
    ↓
Agent Processing
    ↓
Tool Execution (max 1 call)
    ↓
Proposal Data Generation
    ↓
Python Bridge
    ↓
ProposalPanel UI
    ↓
Accept/Reject
```

## Proposal Data Structure

Each proposal contains:

```json
{
  "content": "Generated ODCS content",
  "reason": "Why this change was proposed",
  "section": "metadata|schema|quality|sla|lineage",
  "timestamp": "2026-01-30T10:00:00Z"
}
```

## Agent Processing

### 1. User Input

User sends a request to the agent:

```
"Genera un ODCS de ejemplo para una tabla de clientes"
```

### 2. Agent Analysis

The agent:
- Analyzes the request
- Determines the appropriate action
- Prepares to call a tool (if needed)

### 3. Tool Execution

The agent calls exactly ONE tool:

```python
# Example: _validate_datacontract_tool
result = tool(datacontract_data)
```

**Important**: The agent MUST NOT call tools multiple times. The system enforces this with:
- Tool call counter
- Stop generation flag
- System prompt instructions

### 4. Proposal Generation

After tool execution, the agent generates proposal data:

```python
proposal_data = {
    "content": modified_content,
    "reason": modification_reason,
    "section": current_section,
}
```

## Python Bridge

The Python bridge receives the proposal and creates a response:

```python
# apps/api/python_bridge.py
@app.post("/agent/chat")
async def chat(request: ChatRequest):
    # Process agent stream
    for event in agent_stream:
        if event.get("type") == "complete":
            proposal_data = event.get("proposal_data")
            if proposal_data:
                return ProposalResponse(
                    content=proposal_data["content"],
                    reason=proposal_data["reason"],
                    section=proposal_data["section"],
                )
```

## Frontend UI

### ProposalPanel Component

The ProposalPanel displays the proposal:

```typescript
// apps/web/src/components/ProposalPanel.tsx
interface ProposalPanelProps {
  content: string;
  reason: string;
  section: string;
  onAccept: () => void;
  onReject: () => void;
}

export function ProposalPanel({
  content,
  reason,
  section,
  onAccept,
  onReject,
}: ProposalPanelProps) {
  return (
    <Modal>
      <h2>Proposal for {section}</h2>
      <p>{reason}</p>
      <CodeBlock>{content}</CodeBlock>
      <Button onClick={onAccept}>Accept</Button>
      <Button onClick={onReject}>Reject</Button>
    </Modal>
  );
}
```

### Accept Flow

When user clicks "Accept":

1. Content is applied to editor
2. Modal closes
3. User can continue editing

```typescript
const handleAccept = async () => {
  // Apply content to editor
  editorRef.current?.setValue(proposal.content);

  // Close modal
  setShowProposal(false);

  // Optional: Save changes
  await saveChanges();
};
```

### Reject Flow

When user clicks "Reject":

1. Modal closes
2. Content is discarded
3. User can request new proposal

```typescript
const handleReject = () => {
  // Close modal
  setShowProposal(false);

  // Optional: Log rejection
  logEvent("proposal_rejected", {
    section: proposal.section,
    reason: proposal.reason,
  });
};
```

## Infinite Loop Prevention

The system prevents infinite loops with multiple safeguards:

### 1. Tool Call Counter

```python
# backend/agent/odcs_agent.py
self._tool_call_count = {}
self._max_tool_calls = 1

def _update_editor_content_tool(self, ...):
    tool_name = "_update_editor_content_tool"
    self._tool_call_count[tool_name] = self._tool_call_count.get(tool_name, 0) + 1

    if self._tool_call_count[tool_name] > self._max_tool_calls:
        raise RuntimeError(f"Tool {tool_name} called too many times")

    # ... tool logic ...
    self._stop_generation = True
    return {"stop_generation": True}
```

### 2. Stop Generation Flag

```python
# backend/agent/odcs_agent.py
self._stop_generation = False

def process_user_input_stream(self, user_input: str):
    self._stop_generation = False
    self._tool_call_count = {}

    # ... process input ...

    if self._stop_generation:
        # Stop yielding events
        break
```

### 3. System Prompt Instructions

```python
# backend/agent/professional_prompts.py
SYSTEM_PROMPT = """
...
CRITICAL RULES:
1. Call tools EXACTLY ONCE per request
2. Do NOT call the same tool multiple times
3. After tool returns success, STOP GENERATION IMMEDIATELY
4. Do NOT continue processing after tool execution
...
"""
```

## Testing

### Unit Tests

Test individual components:

```bash
pytest backend/tests/unit/test_agent.py -v
```

### Property Tests

Test with random inputs (100+ iterations):

```bash
pytest backend/tests/property/test_agent_single_tool_call.py -v
```

### Integration Tests

Test full flow:

```bash
pytest backend/tests/integration/test_agent_proposal_flow.py -v
```

### Manual Testing

1. Start services:
   ```bash
   .\scripts\start-react-ide.ps1
   ```

2. Test proposal generation:
   - Open chat
   - Send: "Genera un ODCS de ejemplo"
   - Verify ProposalPanel appears
   - Click Accept/Reject

3. Check logs:
   ```bash
   # Python bridge logs
   tail -f logs/python_bridge.log

   # Agent logs
   tail -f logs/agent.log
   ```

## Troubleshooting

### Proposal Not Appearing

1. Check Python bridge logs for errors
2. Verify proposal_data is in event
3. Check frontend console for errors
4. Verify API response format

### Infinite Loop

1. Check tool call counter in logs
2. Verify stop_generation flag is set
3. Check system prompt is loaded
4. Restart services

### Content Not Applied

1. Verify Accept button is clicked
2. Check editor reference is valid
3. Verify content format is correct
4. Check for JavaScript errors in console

## Best Practices

1. **Always validate proposal data** before displaying
2. **Show reason to user** for transparency
3. **Allow rejection** without penalty
4. **Log all proposals** for monitoring
5. **Test with various inputs** to catch edge cases
6. **Monitor tool call counts** in production
7. **Set timeouts** for proposal generation (< 10s)

## References

- [Agent Architecture](../../docs/design/architecture.md)
- [Configuration Guide](./configuration.md)
- [Testing Guide](./testing.md)
