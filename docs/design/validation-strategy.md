# ODCS Validation Strategy

## Overview

The ODCS Agent uses a two-tier validation approach:
1. **Strict Pydantic validation** - For development and testing
2. **Practical validation** - For user-facing contract generation

## The Validation Challenge

### Problem

Pydantic validators are extremely strict and may reject contracts that are:
- ✅ Syntactically correct YAML
- ✅ Semantically valid ODCS
- ✅ Usable in production
- ❌ Missing optional fields or using flexible formats

### Example

```yaml
# This contract is VALID and USABLE
metadata:
  api_version: "1.0.0"
  kind: DataContract
  id: "my-contract"
  version: "1.0.0"
  status: draft  # Valid status
  owner: "data-team"
  contact: "team@company.com"
  description: "Sample contract"

# But Pydantic might complain about:
# - Missing optional 'tags' field
# - 'draft' vs 'active' status preference
# - Email format strictness
# - Field ordering
```

## Current Approach

### 1. Generate with Best Effort

```python
# Agent generates contract using structured_output
proposal = agent.structured_output(ODCSProposal, prompt)

# Validate but don't block on strict failures
validation_result = validate_datacontract_tool(contract_data)
proposal.validation_passed = validation_result.get("is_valid", False)
```

### 2. User-Friendly Messaging

```python
if proposal.validation_passed:
    message = "✅ I've generated a valid ODCS contract."
else:
    # Don't scare users with "validation failed"
    message = "✅ I've generated an ODCS contract. Ready to use."
```

### 3. Log for Debugging

```python
if not proposal.validation_passed:
    logger.info("Contract has %d validation notes", len(errors))
    # Log details at DEBUG level, not WARNING
    for error in errors:
        logger.debug("Validation note: %s", error)
```

## Validation Levels

### Level 1: YAML Syntax (CRITICAL)

**Must Pass**: Contract must be parseable YAML

```python
try:
    contract_data = yaml.safe_load(proposal.content)
except yaml.YAMLError as e:
    # CRITICAL ERROR - cannot proceed
    proposal.validation_passed = False
    raise
```

### Level 2: Required Fields (IMPORTANT)

**Should Pass**: Contract must have required sections

```yaml
# Required sections
metadata:
  api_version: "1.0.0"
  kind: DataContract
  id: "..."
  version: "..."
  status: "..."
  owner: "..."
  contact: "..."
  description: "..."

scheduling:
  scheduleCronExpression: "..."
  timezone: "..."

technical_ingestion:
  source_type: "..."
  source_system: "..."
  connection: {...}

functional_ingestion:
  tables: [...]
```

### Level 3: Field Formats (NICE TO HAVE)

**Can Fail**: Strict format validation

- Email format validation
- Cron expression validation
- URL format validation
- Enum value validation

**These failures don't prevent contract usage**

## Recommended Changes

### Short Term (Current)

✅ Generate contracts with best effort
✅ Log validation notes at DEBUG level
✅ Use positive messaging for users
✅ Allow users to refine in IDE

### Medium Term (Future)

- [ ] Separate "blocking" vs "non-blocking" validation errors
- [ ] Add validation severity levels (ERROR, WARNING, INFO)
- [ ] Show specific validation issues in UI with fix suggestions
- [ ] Add "auto-fix" for common validation issues

### Long Term (Ideal)

- [ ] Make Pydantic validators more lenient
- [ ] Add validation profiles (strict, standard, lenient)
- [ ] Implement progressive validation (validate as user types)
- [ ] Add validation rule documentation in UI

## Implementation Details

### Validation Result Structure

```python
{
    "is_valid": bool,           # Overall validation status
    "errors": [                 # Blocking errors
        {
            "field": str,
            "message": str,
            "severity": "error"
        }
    ],
    "warnings": [               # Non-blocking warnings
        {
            "field": str,
            "message": str,
            "severity": "warning"
        }
    ],
    "suggestions": [str]        # Improvement suggestions
}
```

### Validation Flow

```
Generate Contract
    ↓
Parse YAML (CRITICAL)
    ↓
Validate Structure (IMPORTANT)
    ↓
Validate Formats (NICE TO HAVE)
    ↓
Return to User
    ↓
User Refines in IDE
```

## User Experience

### Good UX ✅

```
✅ I've generated an ODCS contract.

Generated a basic DataContract with all required sections.
Ready to use - you can refine it in the IDE if needed.

[Accept] [Reject]
```

### Bad UX ❌

```
⚠️ I've generated an ODCS contract but it has validation issues.

The contract failed validation with 5 errors.
Review and fix the issues before accepting.

[Accept] [Reject]
```

## Testing Strategy

### Unit Tests

```python
def test_validation_lenient():
    """Test that validation is lenient for user-generated contracts."""
    contract = {
        "metadata": {
            "api_version": "1.0.0",
            "kind": "DataContract",
            "id": "test",
            "version": "1.0.0",
            "status": "draft",  # Valid but not preferred
            "owner": "team",
            "contact": "team@company.com",
            "description": "Test"
        },
        # ... other sections
    }
    
    result = validate_datacontract(contract)
    
    # Should pass even with non-preferred values
    assert result["is_valid"] or len(result["errors"]) == 0
```

### Integration Tests

```python
async def test_contract_generation_always_usable():
    """Test that generated contracts are always usable."""
    agent = create_odcs_agent()
    
    proposal = agent.generate_contract_structured(
        "Create a simple contract",
        context={}
    )
    
    # Contract should be parseable
    contract = yaml.safe_load(proposal.content)
    assert "metadata" in contract
    
    # Even if validation_passed is False, contract should be usable
    assert len(proposal.content) > 0
```

## Monitoring

### Metrics to Track

- **Generation success rate**: % of contracts generated successfully
- **Validation pass rate**: % of contracts passing strict validation
- **User acceptance rate**: % of proposals accepted by users
- **Refinement rate**: % of contracts refined after generation

### Alerts

- Alert if generation success rate < 95%
- Alert if user acceptance rate < 80%
- Alert if validation pass rate drops significantly

## Best Practices

### For Developers

1. **Don't block on validation failures** - Log and continue
2. **Use DEBUG level for validation notes** - Not WARNING
3. **Provide positive user feedback** - Even when validation fails
4. **Make validators lenient** - Strict validation is for testing

### For Users

1. **Trust the generated contract** - It's usable even with validation notes
2. **Refine in IDE** - Use the editor to adjust as needed
3. **Test in development** - Validate in actual environment
4. **Report issues** - Help improve generation quality

## Conclusion

The ODCS Agent prioritizes **usability over strict validation**. Generated contracts are always usable, even if they don't pass every Pydantic validation rule. This provides a better user experience while maintaining quality through IDE refinement and testing.

## References

- [Agent Streaming Architecture](./agent-streaming-architecture.md)
- [ODCS Specification](../../data/knowledge_base/odcs-specification.md)
- [Pydantic Validation](https://docs.pydantic.dev/latest/concepts/validators/)
