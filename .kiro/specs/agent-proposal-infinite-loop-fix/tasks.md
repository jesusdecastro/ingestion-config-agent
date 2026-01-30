# Agent Proposal Infinite Loop Fix - Tasks

## Phase 1: Fix Event Structure

### Task 1.1: Add proposal_data field to complete event
- [x] Modify `process_user_input_stream` in `src/odcs_agent/agent/odcs_agent.py`
- [x] Create `proposal_data` dictionary to store content
- [x] Capture content immediately when tool is called
- [x] Yield `proposal_data` in complete event
- [x] Test that content is preserved in event

### Task 1.2: Update Python bridge to read proposal_data
- [x] Modify `/agent/chat` endpoint in `apps/api/python_bridge.py`
- [x] Read from `event.get("proposal_data")` instead of `event.get("modified_content")`
- [x] Extract `content` and `reason` from `proposal_data`
- [x] Create `ProposalData` object with extracted values
- [x] Add logging for proposal creation success/failure

## Phase 2: Fix Infinite Loop

### Task 2.1: Add stop_generation flag to tool
- [x] Modify `_update_editor_content_tool` in `src/odcs_agent/agent/odcs_agent.py`
- [x] Add `self._stop_generation = True` when tool is called
- [x] Return `{"stop_generation": True}` in tool response
- [x] Add clear message: "STOP GENERATION NOW"
- [x] Test that flag is set correctly

### Task 2.2: Add tool call counter safeguard
- [x] Add `self._tool_call_count = {}` to `__init__`
- [x] Add `self._max_tool_calls = 1` to `__init__`
- [x] Increment counter in `_update_editor_content_tool`
- [x] Return error if counter exceeds max
- [x] Reset counter at start of `process_user_input_stream`

### Task 2.3: Update system prompt with STOP instruction
- [x] Modify `get_professional_system_prompt` in `src/odcs_agent/agent/professional_prompts.py`
- [x] Add explicit "STOP GENERATION IMMEDIATELY" instruction
- [x] Add "Call tool EXACTLY ONCE" rule
- [x] Add "Do not continue after tool returns success" rule
- [x] Test prompt with various inputs

## Phase 3: Testing

### Task 3.1: Write unit tests
- [x] Test tool call counter in `tests/unit/agent/test_odcs_agent.py`
- [x] Test event structure with proposal_data
- [x] Test content capture before reset
- [x] Test stop_generation flag
- [x] All tests pass

### Task 3.2: Write property tests
- [~] Property test: Single tool call per request
- [~] Property test: Content preservation in event
- [~] Property test: No infinite loops (30s timeout)
- [~] All property tests pass with 100+ iterations

### Task 3.3: Write integration tests
- [~] Test full agent → bridge → UI flow
- [~] Test proposal creation with real agent
- [~] Test Accept button functionality
- [~] Test Reject button functionality
- [~] All integration tests pass

### Task 3.4: Manual testing
- [~] Start services with `.\start-react-ide.ps1`
- [~] Test: "Genera un ODCS de ejemplo"
- [~] Verify exactly 1 tool call in logs
- [~] Verify ProposalPanel appears
- [~] Verify Accept button works
- [~] Verify Reject button works

## Phase 4: Monitoring & Documentation

### Task 4.1: Add monitoring
- [~] Add metric for tool call count
- [~] Add metric for request duration
- [~] Add metric for proposal creation success rate
- [~] Add alert for tool called > 2 times
- [~] Add alert for request > 30 seconds

### Task 4.2: Update documentation
- [~] Update README with new event structure
- [~] Update API docs with proposal_data field
- [~] Add troubleshooting guide for infinite loops
- [~] Add debugging tips for proposal issues
- [~] Update architecture diagrams

## Success Criteria

- [ ] Agent calls tool exactly once per request
- [ ] Python bridge receives actual content (not boolean)
- [ ] ProposalPanel modal appears in UI
- [ ] Accept button applies changes to editor
- [ ] Reject button dismisses modal
- [ ] No infinite loops in logs
- [ ] Response completes in < 10 seconds
- [ ] All tests pass (unit, property, integration)
- [ ] Documentation updated
- [ ] Monitoring in place
