# Conversation Context Management

## Overview

The ConversationContextManager implements hierarchical context management for the ODCS Agent, providing intelligent compression, persistence, and restoration capabilities to maintain coherent conversations across sessions.

## Architecture

### Hierarchical Context Layers

The context manager organizes information into three distinct layers:

```
┌─────────────────────────────────────┐
│     Session Context                 │
│  - User preferences                 │
│  - Experience level                 │
│  - Language preference              │
└─────────────────────────────────────┘
           ↓
┌─────────────────────────────────────┐
│   DataContract Context              │
│  - Current contract state           │
│  - Active section                   │
│  - Completed sections               │
│  - Validation history               │
└─────────────────────────────────────┘
           ↓
┌─────────────────────────────────────┐
│   Conversation Context              │
│  - Message history                  │
│  - Recent topics                    │
│  - Conversation summary             │
└─────────────────────────────────────┘
```

### Context Layer Details

#### Session Context
- **Lifetime**: Entire user session
- **Persistence**: Saved across sessions
- **Contents**: User ID, experience level, language, preferences
- **Purpose**: Personalize agent behavior and communication style

#### DataContract Context
- **Lifetime**: Duration of contract editing
- **Persistence**: Saved with contract
- **Contents**: Contract ID, current section, completed sections, contract data
- **Purpose**: Track progress and maintain contract state

#### Conversation Context
- **Lifetime**: Active conversation
- **Persistence**: Compressed and summarized
- **Contents**: Message history, topics, summaries
- **Purpose**: Enable coherent multi-turn conversations

## Key Features

### 1. Context Size Monitoring

The manager continuously monitors total context size across all layers:

```python
manager = ConversationContextManager(
    max_context_size=10000,      # Maximum characters
    compression_threshold=0.8     # Compress at 80% capacity
)

# Automatic size tracking
current_size = manager.get_context_size()
```

### 2. Intelligent Compression

When context size exceeds the threshold, automatic compression occurs:

**Compression Strategy**:
1. Keep recent messages (last 5)
2. Summarize older messages
3. Preserve essential context (validation errors, decisions)
4. Extract and store key topics

```python
# Automatic compression when threshold reached
manager.add_user_message("Long message...")  # May trigger compression

# Manual compression
manager.compress_context()
```

### 3. Context Persistence

Save and restore context across sessions:

```python
# Save context
manager.save_context()  # Saves to contexts/{session_id}.json

# Restore context
manager.restore_context()  # Loads from storage
```

### 4. Context for Agent

Format context for agent consumption:

```python
context = manager.get_context_for_agent()
# Returns:
# {
#   "session": {...},
#   "datacontract": {...},
#   "conversation": {
#     "recent_messages": [...],
#     "summary": "...",
#     "total_interactions": 42
#   }
# }
```

## Usage Examples

### Basic Usage

```python
from odcs_agent.agent import ConversationContextManager
from odcs_agent.models import ExperienceLevel, ODCSSection

# Initialize manager
manager = ConversationContextManager(
    max_context_size=10000,
    compression_threshold=0.8
)

# Initialize session
manager.initialize_session(
    session_id="user-session-123",
    user_id="user-456",
    experience_level=ExperienceLevel.BEGINNER,
    language="en"
)

# Update DataContract context
manager.update_datacontract_context(
    contract_id="customer-data-v1",
    current_section=ODCSSection.METADATA,
    contract_data={"metadata": {"id": "customer-data-v1"}}
)

# Add conversation messages
manager.add_user_message(
    content="What is Contract ID?",
    intent="field_help",
    context={"section": "metadata"}
)

manager.add_assistant_message(
    content="Contract ID is a unique identifier...",
    suggestions=["Use lowercase", "Include version"]
)

# Get context for agent
agent_context = manager.get_context_for_agent()
```

### Integration with ODCSAgent

```python
class ODCSAgent:
    def __init__(self):
        self.context_manager = ConversationContextManager()
        
    def process_user_input(self, user_input: str, context: dict):
        # Add user message to context
        self.context_manager.add_user_message(
            content=user_input,
            intent=self._analyze_intent(user_input),
            context=context
        )
        
        # Get context for agent processing
        agent_context = self.context_manager.get_context_for_agent()
        
        # Process with agent
        response = self.agent.invoke(user_input, context=agent_context)
        
        # Add assistant response
        self.context_manager.add_assistant_message(
            content=response.message,
            suggestions=response.suggestions
        )
        
        return response
```

### Context Persistence

```python
# Save context at end of session
manager.save_context()

# Restore context when user returns
new_manager = ConversationContextManager(storage_manager=storage)
new_manager.initialize_session("user-session-123")
if new_manager.restore_context():
    print("Context restored successfully")
    # Continue conversation from where user left off
```

### Context Management Operations

```python
# Update session preferences
manager.update_session_preferences({
    "theme": "dark",
    "notifications": True
})

# Clear conversation history (keep session/contract context)
manager.clear_conversation_history()

# Reset all context
manager.reset_context()

# Get context summary
summary = manager.get_context_summary()
print(f"Messages: {summary['message_count']}")
print(f"Size: {summary['context_size']}/{summary['max_size']}")
print(f"Compression needed: {summary['compression_needed']}")
```

## Context Compression Details

### When Compression Occurs

Compression triggers automatically when:
- Context size exceeds `max_context_size * compression_threshold`
- Example: With max=10000 and threshold=0.8, compression at 8000 characters

### Compression Algorithm

1. **Identify Recent Messages**: Keep last 5 messages intact
2. **Summarize Older Messages**: Extract key information:
   - Topics discussed (from intent field)
   - Decisions made (from metadata)
   - Errors encountered (from metadata)
   - Total interaction count
3. **Preserve Essential Context**: Maintain critical information
4. **Update Context**: Replace old messages with summary

### Summary Format

```
Topics discussed: field_help, validation_request, example_request | 
Decisions made: Use incremental mode; Set scheduler to Airflow | 
Errors encountered: Contract ID required; Invalid version format | 
Total interactions: 15
```

## Performance Considerations

### Memory Usage

- **Session Context**: ~1KB per session
- **DataContract Context**: ~5-10KB per contract
- **Conversation Context**: Variable (managed by compression)
- **Total**: Typically 10-20KB per active session

### Compression Impact

- **Frequency**: Only when threshold exceeded
- **Duration**: <100ms for typical conversations
- **Information Loss**: Minimal (preserves essential context)

### Storage Impact

- **Save Operation**: ~50-100ms
- **Restore Operation**: ~50-100ms
- **Storage Size**: ~10-20KB per saved context

## Best Practices

### 1. Set Appropriate Limits

```python
# For short sessions (chat-like)
manager = ConversationContextManager(max_context_size=5000)

# For long sessions (complex contracts)
manager = ConversationContextManager(max_context_size=15000)
```

### 2. Save Context Regularly

```python
# Save after significant milestones
if section_completed:
    manager.save_context()

# Save before session timeout
on_session_timeout:
    manager.save_context()
```

### 3. Monitor Context Size

```python
# Check context health
summary = manager.get_context_summary()
if summary['compression_needed']:
    logger.warning("Context approaching limit")
```

### 4. Use Metadata Effectively

```python
# Add metadata for better summarization
manager.add_assistant_message(
    content="I recommend using incremental mode.",
    metadata={
        "decision": "Use incremental mode for efficiency",
        "section": "functional_ingestion"
    }
)
```

## Integration Points

### With Storage Infrastructure

```python
from odcs_agent.storage import get_storage_manager

storage = get_storage_manager()
manager = ConversationContextManager(storage_manager=storage)
```

### With ODCSAgent

The context manager is integrated into ODCSAgent to replace inline context management:

```python
# Old approach (inline in ODCSAgent)
self.conversation_history = []
self.current_section = None
self.current_datacontract = {}

# New approach (using ConversationContextManager)
self.context_manager = ConversationContextManager()
```

### With Streamlit Interface

```python
# Initialize in session state
if 'context_manager' not in st.session_state:
    st.session_state.context_manager = ConversationContextManager()
    st.session_state.context_manager.initialize_session(
        session_id=st.session_state.session_id
    )
```

## Testing

Comprehensive unit tests cover:
- Context layer creation and serialization
- Message addition and retrieval
- Context size calculation
- Automatic compression triggering
- Context persistence and restoration
- Context summary generation

Run tests:
```bash
pytest tests/unit/agent/test_context_manager.py -v
```

## Future Enhancements

### Planned Features

1. **Semantic Compression**: Use LLM to generate better summaries
2. **Context Prioritization**: Keep most relevant messages, not just recent
3. **Multi-Session Context**: Share context across related sessions
4. **Context Analytics**: Track context usage patterns
5. **Adaptive Thresholds**: Adjust compression based on conversation complexity

### Potential Optimizations

1. **Lazy Loading**: Load context on-demand
2. **Incremental Saves**: Save only changed context layers
3. **Context Caching**: Cache frequently accessed context
4. **Compression Strategies**: Multiple compression algorithms based on content type

## Troubleshooting

### Context Not Persisting

**Problem**: Context not saved between sessions

**Solution**:
```python
# Ensure storage manager is configured
manager = ConversationContextManager(storage_manager=storage)

# Verify save is called
manager.save_context()

# Check storage path
summary = manager.get_context_summary()
print(f"Session ID: {summary['session_id']}")
```

### Context Size Growing Too Large

**Problem**: Context exceeds limits frequently

**Solution**:
```python
# Lower compression threshold
manager = ConversationContextManager(
    max_context_size=10000,
    compression_threshold=0.6  # Compress earlier
)

# Or increase max size
manager = ConversationContextManager(max_context_size=20000)
```

### Compression Losing Important Information

**Problem**: Essential context lost during compression

**Solution**:
```python
# Add metadata to preserve important information
manager.add_assistant_message(
    content="...",
    metadata={
        "decision": "Important decision to preserve",
        "validation_error": "Critical error to remember"
    }
)
```

## References

- Design Document: `.kiro/specs/odcs-agent-core/design.md`
- Requirements: `.kiro/specs/odcs-agent-core/requirements.md` (Req 6.1-6.5)
- Implementation: `src/odcs_agent/agent/context_manager.py`
- Tests: `tests/unit/agent/test_context_manager.py`
