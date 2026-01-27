---
inclusion: fileMatch
fileMatchPattern: 'src/odcs_agent/agent/**/*.py'
---

# Agent Response Optimization

## Core Principle: Efficient, Helpful Communication

Agent responses should be concise, accurate, and directly helpful. Avoid verbosity while maintaining clarity.

## Response Structure

### Optimal Response Format

```python
# ✅ GOOD - Clear structure
"""
[Direct Answer]

[Supporting Detail if needed]

[Next Action/Suggestion]
"""

# Example:
"""
The Contract ID uniquely identifies your DataContract.

Use lowercase letters, numbers, and underscores. Example: "customer_data_v1"

Would you like help choosing an appropriate ID for your use case?
"""
```

### Avoid Over-Explanation

```python
# ❌ BAD - Too verbose
"""
Let me explain what a Contract ID is. A Contract ID is a very important field
that you need to understand. It's used to identify your contract among all the
other contracts in your system. Think of it like a name, but more technical.
You see, when you create a contract, you need to give it an ID so that...
[continues for 500 words]
"""

# ✅ GOOD - Concise and complete
"""
Contract ID: Unique identifier for your DataContract.

Format: lowercase_with_underscores
Example: "customer_orders_pipeline"
"""
```

## Token Efficiency

### Reduce Redundancy

```python
# ❌ BAD - Repetitive
"""
The scheduler field is required. You must provide a scheduler. The scheduler
determines when your pipeline runs. Without a scheduler, the pipeline won't run.
"""

# ✅ GOOD - Concise
"""
Scheduler (Required): Determines when your pipeline runs.

Common options: Airflow, Databricks Workflows, AWS Step Functions
"""
```

### Progressive Disclosure

```python
# ✅ Start with essentials, offer more detail
initial_response = """
Ingestion Mode: FULL or INCREMENTAL

FULL: Replace all data each run
INCREMENTAL: Only new/changed data

Recommendation: INCREMENTAL for large datasets
"""

# Offer detail only if requested
if user_asks_for_more:
    detailed_response = """
    **FULL Mode Details**:
    - Simpler to implement
    - Higher resource usage
    - Best for small datasets (<1GB)
    
    **INCREMENTAL Mode Details**:
    - Requires change tracking
    - More efficient
    - Best for large datasets (>1GB)
    """
```

## Context Management

### Maintain Conversation Context

```python
class ConversationContext:
    """Track conversation for coherent responses."""
    
    def __init__(self):
        self.recent_topics = []
        self.user_preferences = {}
    
    def generate_response(self, query: str) -> str:
        # Reference previous context
        if self.recent_topics and self._is_followup(query):
            context = f"Regarding {self.recent_topics[-1]}, "
        else:
            context = ""
        
        response = self._generate_core_response(query)
        return context + response
```

### Avoid Repeating Information

```python
# ❌ BAD - Repeating what user just said
User: "I want to use Airflow as my scheduler"
Agent: "You want to use Airflow as your scheduler. Airflow is a scheduler..."

# ✅ GOOD - Acknowledge and add value
User: "I want to use Airflow as my scheduler"
Agent: "Great choice. I'll configure Airflow as your scheduler. You'll also need to specify the schedule (e.g., daily, hourly)."
```

## Error Handling

### Clear, Actionable Errors

```python
# ❌ BAD - Technical dump
"""
ValidationError: Field 'contract_id' failed validation at line 42 in validator.py
Traceback: [stack trace]
"""

# ✅ GOOD - User-friendly
"""
Contract ID is required and cannot be empty.

Please provide a unique identifier like "customer_data_v1"
"""
```

### Graceful Degradation

```python
# ✅ Handle failures gracefully
try:
    response = generate_detailed_response(query)
except Exception:
    # Fallback to simpler response
    response = generate_basic_response(query)
    response += "\n\n(Detailed analysis unavailable - showing basic guidance)"
```

## Suggestion Quality

### Prioritize Suggestions

```python
# ❌ BAD - Too many suggestions
return [
    "Add description",
    "Add tags",
    "Add documentation",
    "Add owner email",
    # ... 15 more suggestions
]

# ✅ GOOD - Top 3 most impactful
return [
    "Add description to clarify contract purpose",
    "Define data quality rules for validation",
    "Specify incremental mode for better performance"
]
```

### Contextual Suggestions

```python
def generate_suggestions(data: dict, section: str) -> list[str]:
    """Generate contextual, actionable suggestions."""
    
    suggestions = []
    
    # Critical issues first
    if not data.get('required_field'):
        suggestions.append("Add required field: [field_name]")
    
    # Best practices second
    if data.get('mode') == 'FULL' and data.get('size') == 'large':
        suggestions.append("Consider INCREMENTAL mode for large datasets")
    
    # Optimizations last
    if not data.get('caching_enabled'):
        suggestions.append("Enable caching to improve performance")
    
    return suggestions[:3]  # Max 3 suggestions
```

## Response Time Optimization

### Stream Long Responses

```python
async def generate_response(query: str):
    """Stream response for better perceived performance."""
    
    # Immediate acknowledgment
    yield "Analyzing your question..."
    
    # Stream response chunks
    async for chunk in llm.stream(query):
        yield chunk
    
    # Target: First chunk < 1 second
```

### Cache Common Responses

```python
class ResponseCache:
    """Cache frequently requested information."""
    
    def __init__(self):
        self.cache = {}
    
    def get_response(self, query: str) -> Optional[str]:
        # Check cache for common queries
        normalized = self._normalize_query(query)
        return self.cache.get(normalized)
    
    def cache_response(self, query: str, response: str):
        normalized = self._normalize_query(query)
        self.cache[normalized] = response
```

## Validation Feedback

### Structured Validation Results

```python
# ✅ GOOD - Clear structure
"""
Validation Results:

✅ Passed (3):
- Contract ID format valid
- Version follows semantic versioning
- Owner specified

❌ Failed (2):
- Description: Required field missing
- Schedule: Invalid cron expression "* * *"

Fix these 2 issues to proceed.
"""

# ❌ BAD - Unstructured
"""
Some fields are valid but others aren't. The contract ID looks good and the
version is fine too. However, you're missing a description and the schedule
format is wrong...
"""
```

## Knowledge Retrieval

### Accurate Information Only

```python
def retrieve_knowledge(query: str) -> str:
    """Retrieve accurate information or admit uncertainty."""
    
    results = knowledge_base.search(query)
    
    if results.confidence < 0.7:
        return """
        I don't have confident information about that specific topic.
        
        I can help with:
        - General ODCS structure
        - Common configuration patterns
        - Validation requirements
        
        What would you like to know?
        """
    
    return results.content
```

### Source Attribution

```python
# ✅ Provide sources for complex information
"""
According to ODCS specification v2.0:

"Incremental ingestion requires a watermark column for change tracking."

Source: ODCS Ingestion Patterns Guide, Section 3.2
"""
```

## Testing Response Quality

### Quality Metrics

```python
def assess_response_quality(response: str) -> dict:
    """Measure response quality metrics."""
    
    return {
        'length': len(response),
        'clarity_score': calculate_clarity(response),
        'actionability': has_clear_next_steps(response),
        'token_efficiency': useful_info_per_token(response),
        'redundancy': detect_redundancy(response)
    }

# Target metrics:
# - Length: 50-300 words for most responses
# - Clarity: > 0.8
# - Actionability: True for guidance responses
# - Token efficiency: > 0.7
# - Redundancy: < 0.2
```

## Key Principles

1. **Be Concise**: Say more with fewer words
2. **Be Accurate**: Never guess or make up information
3. **Be Actionable**: Provide clear next steps
4. **Be Contextual**: Remember conversation history
5. **Be Efficient**: Optimize token usage
6. **Be Helpful**: Focus on user success
7. **Be Clear**: Simple language over jargon
8. **Be Structured**: Organize information logically
9. **Be Honest**: Admit uncertainty when appropriate
10. **Be Fast**: Optimize response time

## Implementation Checklist

- [ ] Reduce average response length by 30%
- [ ] Implement response caching for common queries
- [ ] Add conversation context tracking
- [ ] Structure validation feedback clearly
- [ ] Prioritize suggestions (max 3)
- [ ] Stream long responses
- [ ] Add confidence scoring for knowledge retrieval
- [ ] Implement graceful error handling
- [ ] Test response quality metrics
- [ ] Monitor token efficiency
