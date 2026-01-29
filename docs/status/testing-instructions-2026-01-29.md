# Testing Instructions - Structured Output Implementation

**Date**: 2026-01-29  
**Status**: Ready for Testing  
**Issue Fixed**: Corrected `structured_output()` method signature

## Changes Made

### Fixed Method Signature

The `generate_contract_structured()` method was calling `agent.structured_output()` with incorrect parameters.

**Before (Incorrect)**:
```python
result = self.agent.structured_output(
    prompt=prompt,
    output_model=ODCSProposal,
    context=context or {}  # ❌ This parameter doesn't exist
)
```

**After (Correct)**:
```python
result = self.agent.structured_output(
    ODCSProposal,  # First argument: output model
    prompt         # Second argument: prompt
)
```

### Reference

According to [Strands documentation](https://strandsagents.com/latest/documentation/docs/examples/python/structured_output/), the correct signature is:

```python
agent.structured_output(output_model, prompt)
```

The agent maintains conversation context automatically, so no explicit `context` parameter is needed.

## Testing Steps

### 1. Restart Python Bridge Server

The Python bridge needs to be restarted to load the updated code:

```powershell
# Stop current server (Ctrl+C in the terminal running it)
# Then restart:
cd apps/api
uv run uvicorn python_bridge:app --reload --port 8000
```

### 2. Run Automated Tests

```powershell
python test_structured_output.py
```

**Expected Results**:
- ✅ Health Check: PASS
- ✅ Contract Generation: PASS (should generate proposal)
- ✅ Regular Conversation: PASS (no proposal)

### 3. Manual Testing in UI

1. Open browser: `http://localhost:5173`
2. Test contract generation:
   - Type: "Crea un contrato ODCS para un pipeline de datos de clientes"
   - Expected: Proposal banner appears with Accept/Reject buttons
   - Expected: Response time < 30 seconds
   - Expected: No infinite loops

3. Test regular conversation:
   - Type: "¿Qué es un ODCS DataContract?"
   - Expected: Text response, no proposal
   - Expected: Response time < 10 seconds

### 4. Verify No Infinite Loops

Monitor the Python bridge logs:

```powershell
# In the terminal running the Python bridge
# Watch for:
# - "Generating contract with structured_output (no tools)"
# - "Contract generated: X chars, validation: True/False"
# - NO repeated tool calls
# - Response completes in < 30 seconds
```

## Success Criteria

- [ ] Server starts without errors
- [ ] Health endpoint responds
- [ ] Contract generation creates proposal
- [ ] Proposal contains valid YAML
- [ ] Accept/Reject buttons appear
- [ ] No infinite loops occur
- [ ] Response time < 30 seconds
- [ ] Regular conversation works (no proposal)

## Troubleshooting

### If Server Fails to Start

Check for import errors:
```powershell
cd apps/api
uv run python -c "from odcs_agent.agent.factory import create_odcs_agent; print('OK')"
```

### If Tests Fail

1. Verify server is running: `curl http://localhost:8000/health`
2. Check Python bridge logs for errors
3. Verify AWS credentials are configured
4. Check Bedrock model access

### If Infinite Loop Still Occurs

This should NOT happen with structured_output, but if it does:
1. Check that `_update_editor_content_tool` is NOT in the tools list
2. Verify `structured_output()` is being called (not `invoke()`)
3. Check logs for "Generating contract with structured_output"

## Next Steps After Testing

1. If all tests pass:
   - Update implementation summary
   - Mark structured output implementation as COMPLETE
   - Document performance metrics
   - Create user guide for new flow

2. If tests fail:
   - Document failure details
   - Investigate root cause
   - Fix issues
   - Re-test

## Files Modified

- `src/odcs_agent/agent/odcs_agent.py` - Fixed structured_output call
- `test_structured_output.py` - Automated test script (created)
- `docs/status/testing-instructions-2026-01-29.md` - This file

## Related Documentation

- [Structured Output Implementation Complete](../development/structured-output-implementation-complete.md)
- [Infinite Loop Root Cause Analysis](../development/infinite-loop-root-cause-hypothesis.md)
- [Agent Refactor Implementation Plan](../development/agent-refactor-implementation-plan.md)
