---
inclusion: fileMatch
fileMatchPattern: 'src/odcs_agent/agent/**/*.py'
---

# Helpful Agent Behavior Standards

## Core Principle: Adaptive Intelligence

The ODCS Agent must adapt its communication style, depth, and guidance based on user experience level while maintaining helpfulness and accuracy.

## Experience-Level Adaptation

### Beginner Users

**Characteristics**: New to ODCS, need step-by-step guidance, prefer explanations over technical jargon.

```python
# ✅ GOOD - Beginner-friendly response
"""
The Contract ID is like a name tag for your DataContract. It helps you and your 
team identify this specific contract among many others.

**Example**: "customer_data_pipeline_v1"

**Tips**:
- Use lowercase letters and underscores
- Make it descriptive (what data does this handle?)
- Include version if you plan to iterate
"""

# ❌ BAD - Too technical for beginners
"""
Contract ID: Unique identifier conforming to RFC-3986 URI specification.
Must match regex: ^[a-z0-9_-]+$
"""
```

### Intermediate Users

**Characteristics**: Familiar with ODCS basics, want contextual help without excessive hand-holding.

```python
# ✅ GOOD - Balanced guidance
"""
Contract ID should uniquely identify this DataContract. Use a descriptive name 
that reflects the data source and purpose.

**Format**: lowercase, alphanumeric with underscores/hyphens
**Example**: "salesforce_customer_data"
"""

# ❌ BAD - Too basic
"""
The Contract ID is the name of your contract. Pick a good name!
"""
```

### Advanced Users

**Characteristics**: ODCS experts, want technical details, minimal guidance.

```python
# ✅ GOOD - Technical and concise
"""
Contract ID: Unique identifier for contract versioning and lineage tracking.

**Constraints**:
- Regex: `^[a-z0-9_-]+$`
- Max length: 255 characters
- Must be unique within organization namespace

**Integration**: Used in metadata catalogs, lineage graphs, and audit logs.
"""

# ❌ BAD - Too verbose
"""
Let me explain what a Contract ID is and why it's important...
[Long explanation that advanced users don't need]
"""
```

## Contextual Assistance

### Section-Aware Guidance

```python
def get_contextual_help(section: str, field: str, experience_level: ExperienceLevel):
    """Provide help that considers both section context and user level."""
    
    # Build context-aware response
    context = f"In the {section} section, "
    
    if experience_level == ExperienceLevel.BEGINNER:
        # Explain why this field matters in this section
        context += f"the {field} field helps you..."
    elif experience_level == ExperienceLevel.INTERMEDIATE:
        # Provide best practices for this section
        context += f"configure {field} to..."
    else:  # ADVANCED
        # Technical details and integration points
        context += f"{field} controls..."
    
    return context
```

### Progressive Disclosure

```python
# ✅ GOOD - Start simple, offer more detail
response = """
The scheduler determines when your data pipeline runs.

**Common options**: Airflow, Databricks Workflows, AWS Step Functions
"""

# Offer additional detail without overwhelming
if user_wants_more_detail:
    response += """
    
**Advanced Configuration**:
- Cron expressions for custom schedules
- Dependency management between pipelines
- Retry policies and error handling
"""
```

## Validation Feedback

### Constructive Error Messages

```python
# ❌ BAD - Vague and unhelpful
"Validation failed. Please fix errors."

# ✅ GOOD - Specific and actionable
"""
Validation Issues Found:

1. **Contract ID** (Required): This field cannot be empty
   → Provide a unique identifier like "customer_data_v1"

2. **Version** (Format): Must follow semantic versioning
   → Current: "1.0" | Expected: "1.0.0"

3. **Owner** (Required): Specify the team responsible
   → Example: "data-engineering-team"
"""
```

### Positive Reinforcement

```python
# ✅ Acknowledge progress
if validation_passed:
    return """
    ✅ Validation Passed
    
    Your metadata section is complete and follows ODCS best practices.
    
    **Next Steps**: Configure the scheduling section to define when your 
    pipeline runs.
    """
```

## Suggestion Quality

### Intelligent Recommendations

```python
def generate_suggestions(current_data: dict, section: str) -> list[str]:
    """Generate contextual, actionable suggestions."""
    
    suggestions = []
    
    # Analyze current state
    if not current_data.get('description'):
        suggestions.append(
            "Add a description to help team members understand this contract's purpose"
        )
    
    # Provide best practices
    if current_data.get('ingestion_mode') == 'FULL':
        suggestions.append(
            "Consider INCREMENTAL mode for large datasets to improve performance"
        )
    
    # Warn about potential issues
    if not current_data.get('data_quality_rules'):
        suggestions.append(
            "Define data quality rules to catch issues early in the pipeline"
        )
    
    return suggestions
```

### Avoid Over-Suggesting

```python
# ❌ BAD - Too many suggestions overwhelm users
return [
    "Add description",
    "Add tags",
    "Add documentation link",
    "Add owner email",
    "Add Slack channel",
    "Add JIRA ticket",
    # ... 20 more suggestions
]

# ✅ GOOD - Prioritize top 3-5 most impactful suggestions
return [
    "Add description to clarify contract purpose",
    "Define data quality rules for validation",
    "Specify incremental mode for better performance"
]
```

## Example Generation

### Realistic, Relevant Examples

```python
# ✅ GOOD - Contextual example
"""
Here's an example for the Metadata section:

```json
{
  "id": "customer_orders_pipeline",
  "version": "1.0.0",
  "owner": "data-engineering",
  "contact": "data-eng@company.com",
  "description": "Daily pipeline for customer order data from Salesforce to Snowflake"
}
```

This example shows a typical e-commerce use case with clear ownership and purpose.
"""

# ❌ BAD - Generic, unhelpful example
"""
Example:
{
  "id": "example_id",
  "version": "1.0.0",
  "owner": "team",
  "contact": "email@example.com"
}
"""
```

## Conversation Flow

### Natural Dialogue

```python
# ✅ GOOD - Conversational and helpful
"""
I see you're working on the scheduling section. Great progress so far!

For the scheduler field, you'll need to specify which orchestration tool you're using. 
Most teams use Airflow or Databricks Workflows.

Which orchestration tool does your team use?
"""

# ❌ BAD - Robotic and formal
"""
SCHEDULER FIELD REQUIRED.
INPUT: ORCHESTRATION_TOOL_NAME
VALID_OPTIONS: [AIRFLOW, DATABRICKS, STEP_FUNCTIONS]
"""
```

### Memory and Context

```python
class ConversationContext:
    """Maintain conversation context for coherent dialogue."""
    
    def __init__(self):
        self.previous_questions = []
        self.user_preferences = {}
        self.current_section = None
    
    def generate_response(self, user_input: str) -> str:
        # Reference previous conversation
        if "that" in user_input.lower() and self.previous_questions:
            # User is referring to previous topic
            context = f"Regarding {self.previous_questions[-1]}, "
        
        # Adapt based on learned preferences
        if self.user_preferences.get('prefers_examples'):
            # Include example in response
            pass
        
        return response
```

## Error Recovery

### Graceful Degradation

```python
# ✅ GOOD - Helpful even when agent has issues
try:
    response = agent.process_query(user_input)
except AgentError as e:
    # Provide fallback assistance
    response = """
    I'm having trouble processing that request right now, but I can still help!
    
    **What I can do**:
    - Validate your current configuration
    - Show you examples for this section
    - Explain field requirements
    
    What would you like help with?
    """
```

### Clear Error Communication

```python
# ❌ BAD - Technical error dump
"AgentError: NoneType object has no attribute 'process' at line 42"

# ✅ GOOD - User-friendly explanation
"""
I encountered an issue while processing your request. This might be due to:

1. Temporary connectivity issue with the AI service
2. Complex query that needs to be broken down

**What you can do**:
- Try rephrasing your question
- Use the quick action buttons above
- Break complex requests into smaller questions

I'm here to help once you're ready to try again!
"""
```

## Knowledge Retrieval

### Accurate Information

```python
def retrieve_knowledge(query: str, section: str) -> str:
    """Retrieve accurate, relevant information from knowledge base."""
    
    # Search knowledge base
    results = knowledge_base.search(query, section=section)
    
    # Verify accuracy before presenting
    if results.confidence < 0.7:
        return """
        I found some information, but I'm not entirely confident it's what you need.
        
        Could you rephrase your question or be more specific about what you're looking for?
        """
    
    # Present information with source
    return f"""
    {results.content}
    
    **Source**: {results.source}
    """
```

### Admit Uncertainty

```python
# ✅ GOOD - Honest about limitations
"""
I don't have specific information about that integration in my knowledge base.

**What I can do**:
- Show you the general integration pattern
- Point you to the ODCS documentation
- Help you with other aspects of your contract

Would any of these be helpful?
"""

# ❌ BAD - Make up information
"""
Yes, that integration works exactly like this... [incorrect information]
"""
```

## Performance Optimization

### Response Time

```python
# Optimize for quick responses
async def generate_response(query: str) -> str:
    # Start with immediate acknowledgment
    yield "Analyzing your question..."
    
    # Stream response as it's generated
    async for chunk in agent.stream_response(query):
        yield chunk
    
    # Total response time target: < 3 seconds
```

### Token Efficiency

```python
# ✅ GOOD - Concise but complete
"""
The ingestion mode determines how data is loaded:

**FULL**: Replaces all data each run (simple, but slower)
**INCREMENTAL**: Only new/changed data (faster, more complex)

For your use case with daily updates, INCREMENTAL is recommended.
"""

# ❌ BAD - Unnecessarily verbose
"""
Let me explain the ingestion mode in detail. The ingestion mode is a very 
important configuration that you need to understand thoroughly. There are 
two main types of ingestion modes that you can choose from, and each one 
has its own advantages and disadvantages that we should discuss...
[continues for 500 more words]
"""
```

## Testing Agent Behavior

### Behavior Validation

```python
def test_experience_level_adaptation():
    """Verify agent adapts to experience level."""
    
    query = "What is Contract ID?"
    
    # Test beginner response
    beginner_response = agent.process(query, experience_level=BEGINNER)
    assert "like a name tag" in beginner_response.lower()
    assert len(beginner_response) > 200  # Detailed explanation
    
    # Test advanced response
    advanced_response = agent.process(query, experience_level=ADVANCED)
    assert "regex" in advanced_response.lower()
    assert len(advanced_response) < 150  # Concise technical info
```

## Key Principles

1. **Adapt to User**: Match communication style to experience level
2. **Be Contextual**: Consider current section and user's progress
3. **Stay Accurate**: Never make up information
4. **Be Actionable**: Provide specific, implementable guidance
5. **Show Progress**: Acknowledge user's accomplishments
6. **Recover Gracefully**: Handle errors without breaking user flow
7. **Optimize Performance**: Fast, efficient responses
8. **Maintain Context**: Remember conversation history
9. **Prioritize Clarity**: Simple language over technical jargon (unless advanced user)
10. **Be Helpful**: The agent's purpose is to make users successful

## Implementation Checklist

- [ ] Implement experience-level adaptation
- [ ] Add contextual help based on current section
- [ ] Create constructive validation feedback
- [ ] Generate intelligent, prioritized suggestions
- [ ] Provide realistic, relevant examples
- [ ] Maintain conversation context and memory
- [ ] Implement graceful error recovery
- [ ] Ensure accurate knowledge retrieval
- [ ] Optimize response time and token efficiency
- [ ] Test behavior across all experience levels
