# Agent Streaming and Editor Integration Analysis

**Date**: 2026-01-27  
**Status**: Analysis Complete  
**Purpose**: Evaluate streaming capabilities and editor integration for ODCS IDE

## Executive Summary

This document analyzes the requirements and implementation strategy for:
1. **Streaming agent responses** in the chat interface
2. **Editor content modification** through agent tools
3. **Thought process visualization** during agent execution
4. **Multi-language support** for agent responses

## Current Implementation Status

### ✅ Already Implemented

1. **Editor Modification Tool** (`_update_editor_content_tool`)
   - Location: `src/odcs_agent/agent/odcs_agent.py` (lines 220-245)
   - Functionality: Agent can modify editor content via tool
   - Storage: Uses `_modified_content` and `_modification_reason` attributes
   - Integration: `AgentResponse` model includes `modified_content` and `modification_reason` fields

2. **Agent-Chat Connection**
   - Location: `src/odcs_agent/interface/components/enhanced_chat.py` (line 403)
   - Method: `_handle_chat_message()` calls `agent.process_user_input()`
   - Response handling: Checks for `modified_content` in agent response
   - Editor update: Updates `session_data["content"]` when agent modifies content

3. **Strands Agent Framework**
   - Framework: Strands Agents with Bedrock Claude 4.5
   - Model: Uses inference profile `eu.anthropic.claude-sonnet-4-5-20250929-v1:0`
   - Tools: 6 tools registered (@tool decorator)
   - Async support: Uses `invoke_async()` method

### ❌ Not Yet Implemented

1. **Streaming Responses**
   - Current: Blocking `invoke_async()` call
   - Missing: `stream_async()` implementation
   - Impact: User sees no feedback during agent thinking

2. **Thought Process Visualization**
   - Current: No intermediate events shown
   - Missing: Tool usage, reasoning steps display
   - Impact: User doesn't understand what agent is doing

3. **Multi-language Support**
   - Current: System prompt is English-only
   - Missing: Language detection and adaptation
   - Impact: Agent doesn't respond in user's language

## Streaming Implementation Strategy

### 1. Strands Agent Streaming API

**Available Methods:**
- `agent.stream_async(prompt, context)` - Returns async iterator
- Events include: text deltas, tool usage, lifecycle events

**Event Types (from Strands documentation):**
```python
{
    "init_event_loop": bool,      # Event loop initialized
    "start_event_loop": bool,     # Cycle starting
    "message": {...},             # New message created
    "current_tool_use": {...},    # Tool being used
    "data": str,                  # Text chunk
    "result": {...},              # Final result
    "force_stop": bool            # Stopped early
}
```

### 2. Streamlit Streaming Integration

**Streamlit Capabilities:**
- `st.write_stream()` - Built-in streaming support
- `st.empty()` - Placeholder for dynamic updates
- `st.markdown()` with `unsafe_allow_html=True` - Custom HTML updates

**Recommended Approach:**
```python
# Create placeholder for streaming content
message_placeholder = st.empty()
full_response = ""

# Stream agent response
async for event in agent.stream_async(user_input, context):
    if "data" in event:
        full_response += event["data"]
        message_placeholder.markdown(full_response + "▌")  # Cursor effect
    elif "current_tool_use" in event:
        tool_name = event["current_tool_use"].get("name")
        message_placeholder.info(f"🔧 Using tool: {tool_name}")

# Final update
message_placeholder.markdown(full_response)
```

### 3. Thought Process Visualization

**Strategy: Show intermediate steps during streaming**

**Visual Design:**
```
┌─────────────────────────────────────┐
│ 🤔 Thinking...                      │
│                                     │
│ ✓ Analyzing your request            │
│ ⏳ Searching ODCS documentation...  │
│ ✓ Found 3 relevant examples         │
│ ⏳ Validating current contract...   │
│ ✓ Validation complete               │
│ ⏳ Generating response...            │
│                                     │
│ [Response appears here]             │
└─────────────────────────────────────┘
```

**Implementation:**
```python
async def stream_with_thought_process(agent, user_input, context):
    """Stream agent response with thought process visualization."""
    
    # Create containers
    thought_container = st.empty()
    response_container = st.empty()
    
    thoughts = []
    full_response = ""
    
    async for event in agent.stream_async(user_input, context):
        # Track tool usage
        if "current_tool_use" in event:
            tool_name = event["current_tool_use"].get("name")
            tool_display = {
                "_validate_datacontract_tool": "Validating contract",
                "_search_odcs_documentation_tool": "Searching documentation",
                "_update_editor_content_tool": "Updating editor",
                "_load_template_tool": "Loading template",
            }.get(tool_name, f"Using {tool_name}")
            
            thoughts.append(f"⏳ {tool_display}...")
            thought_container.markdown("\n".join(thoughts))
        
        # Track completion
        if "result" in event:
            # Mark last thought as complete
            if thoughts:
                thoughts[-1] = thoughts[-1].replace("⏳", "✓")
                thought_container.markdown("\n".join(thoughts))
        
        # Stream text
        if "data" in event:
            full_response += event["data"]
            response_container.markdown(full_response + "▌")
    
    # Final update - remove cursor
    response_container.markdown(full_response)
    
    # Fade out thoughts after 2 seconds
    await asyncio.sleep(2)
    thought_container.empty()
```

### 4. Multi-Language Support

**Strategy: Detect language and adapt system prompt**

**Language Detection:**
```python
def detect_language(text: str) -> str:
    """Detect language from user input."""
    # Simple heuristic-based detection
    spanish_indicators = ['qué', 'cómo', 'dónde', 'cuándo', 'por qué', 'hola']
    french_indicators = ['qu\'est', 'comment', 'où', 'quand', 'pourquoi', 'bonjour']
    
    text_lower = text.lower()
    
    if any(indicator in text_lower for indicator in spanish_indicators):
        return 'es'
    elif any(indicator in text_lower for indicator in french_indicators):
        return 'fr'
    else:
        return 'en'
```

**Adaptive System Prompt:**
```python
def _get_system_prompt(self, language: str = 'en') -> str:
    """Get system prompt in specified language."""
    
    language_instructions = {
        'en': "Respond in English.",
        'es': "Responde en español. Adapta tu tono y explicaciones al contexto hispanohablante.",
        'fr': "Répondez en français. Adaptez votre ton et vos explications au contexte francophone.",
    }
    
    base_prompt = """You are an expert ODCS assistant..."""
    
    language_instruction = language_instructions.get(language, language_instructions['en'])
    
    return f"{base_prompt}\n\nIMPORTANT: {language_instruction}"
```

**Integration:**
```python
def process_user_input(self, user_input: str, context: Optional[Dict[str, Any]] = None) -> AgentResponse:
    """Process user input with language detection."""
    
    # Detect language
    detected_language = detect_language(user_input)
    
    # Update system prompt if language changed
    if detected_language != getattr(self, '_current_language', 'en'):
        self._current_language = detected_language
        self.agent.system_prompt = self._get_system_prompt(detected_language)
    
    # Continue with streaming...
```

## Implementation Plan

### Phase 1: Basic Streaming (Priority: HIGH)

**Files to Modify:**
1. `src/odcs_agent/interface/components/enhanced_chat.py`
   - Replace `agent.process_user_input()` with streaming version
   - Add `_stream_agent_response()` function
   - Update `_handle_chat_message()` to use streaming

2. `src/odcs_agent/agent/odcs_agent.py`
   - Add `process_user_input_stream()` method
   - Wrap `agent.stream_async()` with error handling
   - Yield events for UI consumption

**Code Changes:**
```python
# enhanced_chat.py
async def _stream_agent_response(agent, user_input, context, placeholder):
    """Stream agent response to placeholder."""
    full_response = ""
    
    try:
        async for event in agent.stream_async(user_input, context):
            if "data" in event:
                full_response += event["data"]
                placeholder.markdown(full_response + "▌")
        
        # Remove cursor
        placeholder.markdown(full_response)
        return full_response
    
    except Exception as e:
        logger.error("Streaming error: %s", e)
        placeholder.error(f"Error: {e}")
        return None
```

### Phase 2: Thought Process Visualization (Priority: MEDIUM)

**Files to Modify:**
1. `src/odcs_agent/interface/components/enhanced_chat.py`
   - Add thought process container
   - Track tool usage events
   - Display intermediate steps

**Visual Components:**
- Collapsible "Thinking process" section
- Real-time tool usage indicators
- Progress animation

### Phase 3: Multi-Language Support (Priority: MEDIUM)

**Files to Modify:**
1. `src/odcs_agent/agent/odcs_agent.py`
   - Add language detection
   - Create language-specific system prompts
   - Update prompt dynamically

2. `src/odcs_agent/config.py`
   - Add language configuration
   - Support language preferences

### Phase 4: Advanced Features (Priority: LOW)

**Potential Enhancements:**
- Typing indicators during tool execution
- Estimated time remaining
- Cancellation support
- Response regeneration
- Language preference persistence

## Technical Considerations

### 1. Async/Await in Streamlit

**Challenge:** Streamlit is synchronous by default

**Solution:** Use `asyncio.run()` or `loop.run_until_complete()`

```python
import asyncio

def _handle_chat_message_streaming(message, session_data, agent):
    """Handle chat with streaming support."""
    
    # Get or create event loop
    try:
        loop = asyncio.get_event_loop()
    except RuntimeError:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
    
    # Run async streaming
    loop.run_until_complete(
        _stream_agent_response_async(agent, message, context, placeholder)
    )
```

### 2. Streamlit Rerun Behavior

**Challenge:** Streamlit reruns entire script on interaction

**Solution:** Use `st.session_state` to track streaming state

```python
if "streaming_active" not in st.session_state:
    st.session_state.streaming_active = False

if st.session_state.streaming_active:
    # Show streaming UI
    pass
else:
    # Show normal UI
    pass
```

### 3. Error Handling

**Streaming Errors:**
- Network timeouts
- Model errors
- Tool execution failures

**Strategy:**
```python
async def safe_stream(agent, prompt, context):
    """Stream with comprehensive error handling."""
    try:
        async for event in agent.stream_async(prompt, context):
            yield event
    except asyncio.TimeoutError:
        yield {"error": "Request timed out. Please try again."}
    except Exception as e:
        logger.error("Streaming error: %s", e)
        yield {"error": f"An error occurred: {str(e)}"}
```

### 4. Performance Optimization

**Considerations:**
- Limit event frequency (debounce updates)
- Buffer small chunks
- Use efficient HTML updates

```python
# Buffer small chunks for smoother display
buffer = ""
buffer_size = 10  # characters

async for event in agent.stream_async(prompt, context):
    if "data" in event:
        buffer += event["data"]
        if len(buffer) >= buffer_size:
            placeholder.markdown(full_response + buffer + "▌")
            full_response += buffer
            buffer = ""
```

## Testing Strategy

### Unit Tests

```python
@pytest.mark.asyncio
async def test_streaming_response():
    """Test agent streaming functionality."""
    agent = create_test_agent()
    
    events = []
    async for event in agent.stream_async("Test prompt"):
        events.append(event)
    
    assert len(events) > 0
    assert any("data" in event for event in events)
```

### Integration Tests

```python
def test_chat_streaming_integration():
    """Test chat component with streaming."""
    # Setup
    session_data = {"chat_history": []}
    agent = create_test_agent()
    
    # Simulate streaming
    _handle_chat_message_streaming("Hello", session_data, agent)
    
    # Verify
    assert len(session_data["chat_history"]) == 2  # User + Assistant
    assert session_data["chat_history"][1]["role"] == "assistant"
```

### Manual Testing Checklist

- [ ] Streaming displays text progressively
- [ ] Tool usage is visible during execution
- [ ] Errors are handled gracefully
- [ ] Editor updates work during streaming
- [ ] Language detection works correctly
- [ ] Thought process is clear and helpful
- [ ] Performance is acceptable (< 100ms per chunk)

## Security Considerations

### 1. Content Validation

**Risk:** Malicious content in streamed responses

**Mitigation:**
```python
import html

def sanitize_stream_content(content: str) -> str:
    """Sanitize streamed content for display."""
    # Escape HTML but allow markdown
    return html.escape(content)
```

### 2. Rate Limiting

**Risk:** Excessive streaming requests

**Mitigation:**
- Implement request throttling
- Track streaming sessions
- Set maximum concurrent streams

### 3. Error Information Disclosure

**Risk:** Exposing internal errors to users

**Mitigation:**
```python
def safe_error_message(error: Exception) -> str:
    """Generate user-safe error message."""
    if isinstance(error, ValidationError):
        return str(error)
    else:
        logger.error("Internal error: %s", error)
        return "An unexpected error occurred. Please try again."
```

## Conclusion

### Summary

The ODCS IDE has a solid foundation for streaming implementation:
- ✅ Editor modification tool exists and works
- ✅ Agent-chat connection is established
- ✅ Strands framework supports streaming
- ❌ Streaming UI not yet implemented
- ❌ Thought process visualization missing
- ❌ Multi-language support not configured

### Recommended Next Steps

1. **Immediate (Week 1):**
   - Implement basic streaming in `enhanced_chat.py`
   - Test with simple prompts
   - Verify editor updates work during streaming

2. **Short-term (Week 2-3):**
   - Add thought process visualization
   - Implement language detection
   - Create adaptive system prompts

3. **Medium-term (Month 2):**
   - Advanced streaming features
   - Performance optimization
   - Comprehensive testing

### Success Metrics

- **User Experience:** Streaming feels responsive (< 100ms first chunk)
- **Functionality:** Editor updates work seamlessly
- **Reliability:** < 1% error rate in streaming
- **Language Support:** Correct language detection > 95%
- **Thought Process:** Users understand what agent is doing

## References

- [Strands Agents Streaming Documentation](https://strandsagents.com/latest/documentation/docs/user-guide/concepts/streaming/async-iterators/)
- [Streamlit Streaming Guide](https://docs.streamlit.io/develop/api-reference/write-magic/st.write_stream)
- [AWS Bedrock Streaming](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/response-streaming.html)
- Current Implementation: `src/odcs_agent/agent/odcs_agent.py`
- Chat Component: `src/odcs_agent/interface/components/enhanced_chat.py`
