# Proposal Flow Verification Checklist

## Pre-Testing Setup

- [ ] Ensure AWS credentials are configured: `.\make.ps1 aws-check`
- [ ] Start full stack: `.\make.ps1 web-full`
- [ ] Verify all services running:
  - Python Bridge: http://localhost:8000/docs
  - Node API: http://localhost:3000/health
  - Web App: http://localhost:5173

## Basic Proposal Flow

### Test 1: Simple Contract Generation

- [ ] Open web app: http://localhost:5173
- [ ] Send message: "Create a simple customer data contract"
- [ ] **Expected**: Agent responds with thinking indicator
- [ ] **Expected**: Proposal appears in chat with Accept/Reject buttons
- [ ] **Expected**: ProposalPanel modal shows diff view
- [ ] Click "Accept Changes"
- [ ] **Expected**: Editor updates with ODCS YAML content
- [ ] **Expected**: Proposal dismisses
- [ ] **Expected**: Success message in chat

### Test 2: Proposal Rejection

- [ ] Send message: "Create a sales analytics contract"
- [ ] **Expected**: Proposal appears
- [ ] Click "Reject"
- [ ] **Expected**: Proposal dismisses
- [ ] **Expected**: Editor content unchanged
- [ ] **Expected**: Rejection message in chat

### Test 3: Multiple Proposals

- [ ] Send message: "Create a finance contract"
- [ ] Accept first proposal
- [ ] Send message: "Add a description field"
- [ ] **Expected**: New proposal with modified content
- [ ] **Expected**: originalContent shows previous contract
- [ ] **Expected**: newContent shows updated contract
- [ ] Accept second proposal
- [ ] **Expected**: Editor shows cumulative changes

## Edge Cases

### Test 4: Invalid Contract Generation

- [ ] Send message: "Create an invalid contract with missing fields"
- [ ] **Expected**: Proposal appears with validation warning
- [ ] **Expected**: Reason mentions validation issues
- [ ] Review diff
- [ ] **Expected**: Can still accept (with warning) or reject

### Test 5: Concurrent Proposals

- [ ] Send message: "Create contract A"
- [ ] While thinking, send: "Create contract B"
- [ ] **Expected**: First proposal completes
- [ ] **Expected**: Second proposal queues or replaces first
- [ ] **Expected**: No UI crashes or state corruption

### Test 6: WebSocket Reconnection

- [ ] Start with proposal open
- [ ] Stop Python bridge: Ctrl+C in terminal
- [ ] **Expected**: WebSocket disconnects
- [ ] Restart Python bridge: `.\make.ps1 python-bridge`
- [ ] **Expected**: WebSocket reconnects automatically
- [ ] Send new message
- [ ] **Expected**: Proposal flow works normally

## UI/UX Verification

### Test 7: Proposal Panel Display

- [ ] Generate proposal
- [ ] **Expected**: Modal appears with backdrop
- [ ] **Expected**: Header shows reason clearly
- [ ] **Expected**: Diff viewer shows changes
- [ ] **Expected**: Accept button is Santander red
- [ ] **Expected**: Reject button is gray
- [ ] **Expected**: Close button (X) works
- [ ] **Expected**: Clicking backdrop closes modal

### Test 8: Loading States

- [ ] Generate proposal
- [ ] Click Accept
- [ ] **Expected**: Button shows "Applying..." with spinner
- [ ] **Expected**: Button is disabled during application
- [ ] **Expected**: Other buttons disabled during application
- [ ] **Expected**: Smooth transition to success state

### Test 9: Chat History

- [ ] Generate and accept 3 proposals
- [ ] Scroll up in chat
- [ ] **Expected**: All proposals visible in history
- [ ] Click on old proposal in chat
- [ ] **Expected**: ProposalPanel reopens with that proposal
- [ ] **Expected**: Can review but not re-accept

## Integration Tests

### Test 10: Editor Sync

- [ ] Manually edit content in editor
- [ ] Generate proposal
- [ ] **Expected**: originalContent matches current editor
- [ ] **Expected**: newContent shows agent's changes
- [ ] Accept proposal
- [ ] **Expected**: Editor updates correctly
- [ ] **Expected**: No content loss

### Test 11: Source Documents

- [ ] Send message: "What are best practices for metadata?"
- [ ] **Expected**: Response includes source documents
- [ ] **Expected**: Source documents appear in chat
- [ ] Generate proposal based on that info
- [ ] **Expected**: Proposal includes relevant best practices

### Test 12: Thought Process

- [ ] Send complex request: "Create a multi-source ETL contract"
- [ ] **Expected**: Thinking indicator appears
- [ ] **Expected**: Thought process streams (if enabled)
- [ ] **Expected**: Final response appears
- [ ] **Expected**: Proposal includes comprehensive contract

## Performance Tests

### Test 13: Large Contracts

- [ ] Send: "Create a contract with 10 data sources"
- [ ] **Expected**: Proposal generates within 10 seconds
- [ ] **Expected**: Diff viewer renders smoothly
- [ ] **Expected**: Accept applies without lag

### Test 14: Rapid Requests

- [ ] Send 5 messages rapidly
- [ ] **Expected**: All messages queue properly
- [ ] **Expected**: Proposals appear in order
- [ ] **Expected**: No state corruption
- [ ] **Expected**: No memory leaks

## Error Handling

### Test 15: Network Errors

- [ ] Disconnect network
- [ ] Send message
- [ ] **Expected**: Error message appears
- [ ] **Expected**: Graceful degradation
- [ ] Reconnect network
- [ ] **Expected**: Auto-recovery

### Test 16: Agent Errors

- [ ] Send: "Generate invalid YAML syntax"
- [ ] **Expected**: Agent handles gracefully
- [ ] **Expected**: Error message is user-friendly
- [ ] **Expected**: Can continue conversation

### Test 17: Validation Errors

- [ ] Generate contract with missing required fields
- [ ] **Expected**: Validation warning in proposal
- [ ] **Expected**: Can still review and accept
- [ ] **Expected**: Validation errors shown in chat

## Browser Compatibility

- [ ] Test in Chrome
- [ ] Test in Firefox
- [ ] Test in Edge
- [ ] Test in Safari (if available)
- [ ] **Expected**: Consistent behavior across browsers

## Accessibility

- [ ] Navigate with keyboard only
- [ ] **Expected**: Can tab through all controls
- [ ] **Expected**: Enter/Space activate buttons
- [ ] **Expected**: Escape closes modal
- [ ] Test with screen reader
- [ ] **Expected**: All elements announced correctly

## Sign-Off

- [ ] All tests passing
- [ ] No console errors
- [ ] No TypeScript errors
- [ ] No accessibility violations
- [ ] Performance acceptable
- [ ] Ready for production

## Notes

Document any issues found:

```
Issue: [Description]
Steps to Reproduce: [Steps]
Expected: [Expected behavior]
Actual: [Actual behavior]
Severity: [Critical/High/Medium/Low]
```
