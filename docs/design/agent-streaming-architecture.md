# Agent Streaming Architecture - Best Practices

## Problem Statement

The ODCS Agent was experiencing issues with:
1. Using deprecated `invoke()` method (Strands only has `stream_async()`)
2. Unpredictable YAML generation in markdown blocks
3. Tool-based editor updates causing complexity
4. No deterministic parsing in UI

## Solution Architecture

### 1. Structured Output Pattern (Recommended)

**Use `structured_output()` for contract generation - NO tools, NO loops**

```python
from backend.models.agent_models import ODCSProposal

# Generate contract with structured output
proposal = agent.structured_output(
    ODCSProposal,  # Pydantic model
    prompt  # Generation prompt
)

# Result is guaranteed to match ODCSProposal schema:
# - content: str (raw YAML, no markdown)
# - reason: str (explanation)
# - format: str ("yaml")
# - validation_passed: bool
```

**Benefits:**
- ✅ Predictable format (Pydantic model)
- ✅ No tool loops or complexity
- ✅ Deterministic parsing in UI
- ✅ Automatic validation
- ✅ Single LLM call

### 2. Streaming for Conversations Only

**Use `stream_async()` for conversational responses**

```python
async def process_conversation(user_input: str):
    """Stream conversational responses."""
    full_response = ""
    
    async for event in agent.stream_async(user_input, context=context):
        # Collect text chunks
        if "data" in event:
            full_response += event["data"]
            yield event  # Stream to UI
        
        # Get final result
        if "result" in event:
            return event["result"]
    
    return full_response
```

**Benefits:**
- ✅ Real-time user feedback
- ✅ Better UX for explanations
- ✅ No blocking waits
- ✅ Progressive rendering

### 3. Decision Flow

```
User Input
    ↓
Analyze Intent (structured_output)
    ↓
    ├─→ generate_contract → structured_output(ODCSProposal)
    │                           ↓
    │                       Validate YAML
    │                           ↓
    │                       Return Proposal
    │
    └─→ conversational → stream_async()
                            ↓
                        Stream chunks
                            ↓
                        Return response
```

## Implementation Details

### Agent Initialization

```python
from strands import Agent
from strands.models import BedrockModel

# Initialize Bedrock model
model = BedrockModel(
    model_id="eu.anthropic.claude-sonnet-4-5-20250929-v1:0",
    temperature=0.7,
    max_tokens=4096,
)

# Create agent with tools (NO editor update tool)
agent = Agent(
    model=model,
    tools=[
        validate_datacontract_tool,
        search_odcs_documentation_tool,
        load_template_tool,
        suggest_field_values_tool,
        analyze_section_tool,
    ],
    system_prompt=get_system_prompt(),
)
```

### Strands Methods Available

| Method | Use Case | Returns |
|--------|----------|---------|
| `structured_output(model, prompt)` | Generate structured data | Pydantic model instance |
| `stream_async(prompt, context)` | Stream conversational responses | AsyncIterator[Event] |
| ~~`invoke()`~~ | ❌ DEPRECATED | N/A |

### Event Types in stream_async()

```python
async for event in agent.stream_async(prompt):
    # Lifecycle events
    if event.get("init_event_loop"):
        # Event loop initialized
    
    if event.get("start_event_loop"):
        # Event loop cycle starting
    
    # Text chunks
    if "data" in event:
        text_chunk = event["data"]
        # Stream to UI
    
    # Tool usage
    if "current_tool_use" in event:
        tool_name = event["current_tool_use"]["name"]
        # Show tool being used
    
    # Final result
    if "result" in event:
        final_result = event["result"]
        # Complete
```

## UI Integration

### Deterministic Parsing

```typescript
// UI receives structured proposal
interface ODCSProposal {
  content: string;      // Raw YAML (no markdown)
  reason: string;       // Explanation
  format: "yaml";       // Always yaml
  validation_passed: boolean;
}

// Parse and display
function handleProposal(proposal: ODCSProposal) {
  // Parse YAML directly (no markdown extraction needed)
  const contract = yaml.parse(proposal.content);
  
  // Show in IDE with accept/reject
  showProposal({
    content: contract,
    reason: proposal.reason,
    valid: proposal.validation_passed,
  });
}
```

### Streaming Display

```typescript
// UI receives streaming events
async function handleConversation(message: string) {
  const response = await fetch('/agent/chat', {
    method: 'POST',
    body: JSON.stringify({ message }),
  });
  
  const reader = response.body.getReader();
  const decoder = new TextDecoder();
  
  while (true) {
    const { done, value } = await reader.read();
    if (done) break;
    
    const chunk = decoder.decode(value);
    // Display chunk in chat
    appendToChat(chunk);
  }
}
```

## Best Practices

### 1. Separate Concerns

- **Contract Generation**: Use `structured_output()` → Predictable format
- **Conversations**: Use `stream_async()` → Real-time feedback
- **Validation**: Use tools → Reusable logic

### 2. Error Handling

```python
try:
    proposal = agent.structured_output(ODCSProposal, prompt)
    
    # Validate generated YAML
    contract_data = yaml.safe_load(proposal.content)
    validation_result = validate_datacontract_tool(contract_data)
    
    proposal.validation_passed = validation_result["is_valid"]
    
except yaml.YAMLError as e:
    logger.error(f"Invalid YAML generated: {e}")
    proposal.validation_passed = False
    
except Exception as e:
    logger.error(f"Generation failed: {e}")
    raise
```

### 3. Prompt Engineering

```python
prompt = f"""Generate a complete ODCS DataContract.

USER REQUEST: {user_message}

CRITICAL FORMAT REQUIREMENTS:
1. Return ONLY raw YAML - NO markdown code blocks (no ```)
2. YAML must be parseable by yaml.safe_load()
3. Use proper YAML indentation (2 spaces per level)
4. Include ALL required sections

RESPONSE FORMAT:
- content: Complete ODCS contract in raw YAML
- reason: Brief explanation
- format: "yaml"
"""
```

### 4. Context Management

```python
# Inject current editor content into context
current_content = yaml.dump(context["datacontract"])

prompt = f"""Generate ODCS contract.

CURRENT CONTENT:
{current_content if current_content else "None"}

USER REQUEST: {user_message}
"""
```

## Migration Guide

### Before (Deprecated)

```python
# ❌ Using invoke() - doesn't exist
response = agent.invoke(prompt, output_schema=Model)

# ❌ Using editor update tool - complex
@tool
def update_editor_content_tool(content: str):
    # Modify editor...
```

### After (Recommended)

```python
# ✅ Using structured_output for generation
proposal = agent.structured_output(ODCSProposal, prompt)

# ✅ Using stream_async for conversation
async for event in agent.stream_async(prompt):
    if "data" in event:
        yield event["data"]
```

## Performance Considerations

### Structured Output
- **Latency**: ~2-5 seconds (single LLM call)
- **Tokens**: ~1000-2000 (depends on contract size)
- **Reliability**: High (Pydantic validation)

### Streaming
- **Latency**: ~100-500ms to first token
- **Tokens**: Variable (depends on conversation)
- **UX**: Excellent (progressive rendering)

## Testing

### Unit Tests

```python
def test_structured_output():
    """Test contract generation with structured output."""
    agent = create_odcs_agent()
    
    proposal = agent.generate_contract_structured(
        "Create a simple contract",
        context={}
    )
    
    assert isinstance(proposal, ODCSProposal)
    assert proposal.format == "yaml"
    assert len(proposal.content) > 0
    
    # Validate YAML is parseable
    contract = yaml.safe_load(proposal.content)
    assert "metadata" in contract
```

### Integration Tests

```python
async def test_streaming():
    """Test conversational streaming."""
    agent = create_odcs_agent()
    
    chunks = []
    async for event in agent.stream_async("What is ODCS?"):
        if "data" in event:
            chunks.append(event["data"])
    
    full_response = "".join(chunks)
    assert len(full_response) > 0
    assert "ODCS" in full_response
```

## Troubleshooting

### Issue: "Agent object has no attribute 'invoke'"

**Cause**: Strands doesn't have `invoke()` method

**Solution**: Use `structured_output()` or `stream_async()`

```python
# ❌ Wrong
response = agent.invoke(prompt)

# ✅ Correct
response = agent.structured_output(Model, prompt)
# or
async for event in agent.stream_async(prompt):
    ...
```

### Issue: YAML in markdown blocks

**Cause**: Prompt doesn't specify raw YAML format

**Solution**: Update prompt to explicitly request raw YAML

```python
prompt = """
CRITICAL: Return ONLY raw YAML - NO markdown code blocks (no ```)
"""
```

### Issue: Unpredictable format in UI

**Cause**: Using tools or streaming for contract generation

**Solution**: Use `structured_output()` with Pydantic model

```python
# Guaranteed format
proposal = agent.structured_output(ODCSProposal, prompt)
assert isinstance(proposal, ODCSProposal)
```

## References

- [Strands Streaming Documentation](https://strandsagents.com/latest/documentation/docs/user-guide/concepts/streaming/)
- [Strands Async Iterators](https://strandsagents.com/1.0.x/documentation/docs/user-guide/concepts/streaming/async-iterators/)
- [Strands Agent API](https://strandsagents.com/latest/documentation/docs/api-reference/python/agent/)

## Summary

**Key Takeaways:**

1. ✅ Use `structured_output()` for contract generation
2. ✅ Use `stream_async()` for conversations
3. ✅ NO `invoke()` method in Strands
4. ✅ NO editor update tools
5. ✅ Deterministic parsing in UI
6. ✅ Pydantic models for predictable formats
7. ✅ Separate concerns: generation vs conversation
