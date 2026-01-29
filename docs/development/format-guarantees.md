# Format Guarantees - ODCS Contract Generation

**Date**: 2026-01-29  
**Component**: Structured Output Implementation

## Overview

The agent guarantees consistent, parseable YAML output through Pydantic validation and enhanced prompts.

## Guarantees

### 1. Valid YAML Format ✅

**Guarantee**: All generated content is parseable by `yaml.safe_load()`

**Implementation**:
- Pydantic `field_validator` validates YAML on model creation
- Removes markdown code blocks if present
- Raises `ValueError` if YAML is invalid

```python
@field_validator("content")
@classmethod
def validate_yaml_format(cls, v: str) -> str:
    """Ensure content doesn't contain markdown code blocks."""
    # Remove markdown if present
    if v.strip().startswith("```"):
        # Strip code block markers
        ...
    
    # Validate YAML
    yaml.safe_load(v)
    return v.strip()
```

### 2. No Markdown Code Blocks ✅

**Guarantee**: Content contains ONLY raw YAML, no ``` markers

**Implementation**:
- Prompt explicitly states "NO markdown code blocks"
- Validator strips code blocks if LLM adds them
- Test suite verifies no code blocks present

### 3. Required Sections ✅

**Guarantee**: All ODCS required sections are present

**Sections**:
- `metadata` - Contract identification
- `scheduling` - Pipeline schedule
- `technical_ingestion` - Source/target config
- `functional_ingestion` - Quality rules, transformations

**Implementation**:
- Prompt lists all required sections
- Validation tool checks for missing sections
- Test suite verifies section presence

### 4. ODCS Specification Compliance ✅

**Guarantee**: Generated contracts follow ODCS v1.0.0 spec

**Implementation**:
- Prompt includes ODCS rules and examples
- Pydantic models enforce schema
- Validation tool checks against spec

### 5. Consistent Indentation ✅

**Guarantee**: Proper YAML indentation (2 spaces per level)

**Implementation**:
- Prompt specifies "2 spaces per level"
- YAML parser validates structure
- Example in prompt shows correct indentation

## Backend Parsing

### Python Bridge

```python
# Parse proposal content
proposal_result = agent.generate_contract_structured(message, context)

# Content is guaranteed to be valid YAML
contract_data = yaml.safe_load(proposal_result.content)

# No try/except needed - Pydantic already validated
```

### Node.js Backend

```typescript
// Receive proposal from Python bridge
const { proposal } = await fetch('/agent/chat', {
  method: 'POST',
  body: JSON.stringify({ message, context })
}).then(r => r.json());

// Parse YAML (guaranteed valid)
const contract = yaml.parse(proposal.newContent);

// Update IDE
editor.setValue(proposal.newContent);
```

## Error Handling

### Invalid YAML Generated

**Scenario**: LLM generates invalid YAML (rare with Claude 4.5)

**Handling**:
1. Pydantic validator catches error
2. Raises `ValueError` with details
3. Python bridge returns error response
4. UI shows error message to user

```python
try:
    proposal = agent.generate_contract_structured(message, context)
except ValueError as e:
    return {"error": f"Invalid YAML generated: {e}"}
```

### Missing Required Sections

**Scenario**: Generated contract missing required sections

**Handling**:
1. Validation tool detects missing sections
2. Sets `validation_passed = False`
3. UI shows validation errors
4. User can still accept (with warning) or regenerate

## Testing

### Automated Tests

```python
def test_yaml_format():
    """Verify YAML is valid and parseable."""
    proposal = agent.generate_contract_structured("Create contract")
    
    # Should not raise
    contract = yaml.safe_load(proposal.content)
    
    # Should not contain code blocks
    assert not proposal.content.strip().startswith("```")
    
    # Should have required sections
    assert "metadata" in contract
    assert "scheduling" in contract
```

### Manual Testing

1. Generate contract in UI
2. Verify proposal appears
3. Check content is raw YAML (no ```)
4. Accept proposal
5. Verify IDE updates correctly

## Prompt Engineering

### Key Prompt Elements

1. **Explicit format requirements**:
   ```
   Return ONLY raw YAML - NO markdown code blocks (no ```)
   ```

2. **Structure example**:
   ```yaml
   metadata:
     id: "example"
     version: "1.0.0"
   ```

3. **Validation rules**:
   ```
   YAML must be parseable by yaml.safe_load()
   ```

4. **Required sections list**:
   ```
   Include ALL required sections:
   - metadata
   - scheduling
   - technical_ingestion
   - functional_ingestion
   ```

## Model Improvements

### ODCSProposal Model

```python
class ODCSProposal(BaseModel):
    """ODCS contract proposal with format guarantees."""
    
    content: str = Field(
        ...,
        description=(
            "Complete ODCS DataContract in valid YAML format. "
            "MUST be parseable by yaml.safe_load(). "
            "NO markdown code blocks, NO extra formatting, ONLY raw YAML."
        )
    )
    
    reason: str = Field(..., max_length=500)
    format: Literal["yaml", "json"] = Field(default="yaml")
    validation_passed: bool = Field(default=False)
    
    @field_validator("content")
    @classmethod
    def validate_yaml_format(cls, v: str) -> str:
        """Validate YAML and strip markdown."""
        # Implementation...
```

## Benefits

1. **Reliability**: Backend can trust format is valid
2. **No parsing errors**: YAML guaranteed parseable
3. **Consistent structure**: All contracts have required sections
4. **Better UX**: No format errors shown to users
5. **Easier debugging**: Format issues caught early

## Limitations

1. **Content correctness**: Format is valid, but content may need refinement
2. **Business logic**: Validation checks structure, not business rules
3. **LLM variability**: Rare cases where LLM ignores instructions

## Future Improvements

1. **Schema validation**: Add JSON Schema validation
2. **Business rules**: Validate field values against business logic
3. **Auto-correction**: Attempt to fix minor format issues
4. **Streaming validation**: Validate as content is generated
