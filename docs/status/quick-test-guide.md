# Quick Test Guide - Proposal Flow

## 🚀 Quick Start (5 minutes)

### 1. Verify Services Running

Open these URLs in your browser:

- ✅ **Frontend**: http://localhost:5173
- ✅ **API Health**: http://localhost:3000/health
- ✅ **Python Bridge**: http://localhost:8000/docs

### 2. Basic Proposal Test

**In the web app (http://localhost:5173):**

1. **Send this message**:
   ```
   Create a customer data pipeline contract
   ```

2. **Expected behavior**:
   - 🤔 "Thinking..." indicator appears
   - 💬 Agent responds with explanation
   - 📋 **Proposal panel appears** with Accept/Reject buttons
   - 📊 Diff viewer shows the generated YAML

3. **Click "Accept Changes"**:
   - ✅ Editor updates with ODCS YAML
   - ✅ Proposal dismisses
   - ✅ Success message in chat

### 3. Verify Proposal in Chat History

1. Scroll up in chat
2. **Expected**: You should see the proposal in the message
3. Click on it again
4. **Expected**: ProposalPanel reopens

## 🧪 Advanced Tests (10 minutes)

### Test 2: Proposal Rejection

```
Create a sales analytics contract
```

- Click **"Reject"**
- ✅ Proposal dismisses
- ✅ Editor unchanged
- ✅ Rejection message in chat

### Test 3: Multiple Proposals

```
Create a finance contract
```
- Accept first proposal
- Send: `Add a description field to metadata`
- ✅ New proposal shows diff from previous
- Accept second proposal
- ✅ Editor shows cumulative changes

### Test 4: Invalid Contract

```
Create a contract with missing required fields
```

- ✅ Proposal appears with validation warning
- ✅ Can still review and accept/reject

### Test 5: Editor Context

1. Manually type in editor:
   ```yaml
   metadata:
     id: test
   ```

2. Send: `Add scheduling section`

3. ✅ Proposal's originalContent matches your manual edit
4. ✅ newContent includes your edit + new scheduling

## 🐛 Troubleshooting

### Proposal Not Appearing?

**Check browser console (F12)**:
```javascript
// Should see WebSocket messages
{ type: 'proposal', proposal: {...} }
{ type: 'complete' }
```

**Check chat store**:
```javascript
// In console
useChatStore.getState().messages
// Last message should have .proposal property
```

### WebSocket Not Connecting?

1. Check API server is running: http://localhost:3000/health
2. Check Python bridge: http://localhost:8000/docs
3. Look for errors in terminal windows

### Agent Not Responding?

1. Check AWS credentials: `.\make.ps1 aws-check`
2. Verify Bedrock access
3. Check Python bridge logs

## ✅ Success Criteria

After testing, you should have:

- [x] Generated at least 1 proposal
- [x] Accepted a proposal successfully
- [x] Rejected a proposal
- [x] Seen proposal in chat history
- [x] Verified editor updates correctly
- [x] No console errors
- [x] No TypeScript errors

## 📊 What to Look For

### Good Signs ✅
- Proposals appear within 5 seconds
- Diff viewer renders smoothly
- Accept/Reject buttons work instantly
- Editor updates without lag
- Chat history maintains proposals
- No console errors

### Bad Signs ❌
- Proposals never appear
- WebSocket disconnects
- Console errors
- Editor doesn't update
- Proposals missing from history
- UI freezes or crashes

## 🔍 Detailed Verification

### Check WebSocket Messages

Open browser DevTools (F12) → Network → WS → Messages:

```json
// You should see these message types:
{ "type": "stream", "content": "..." }
{ "type": "proposal", "proposal": { "newContent": "...", "reason": "..." } }
{ "type": "complete" }
```

### Check Chat Store State

In browser console:
```javascript
// Get chat store
const store = useChatStore.getState();

// Check last message
const lastMsg = store.messages[store.messages.length - 1];
console.log('Last message:', lastMsg);
console.log('Has proposal?', !!lastMsg.proposal);
console.log('Proposal content:', lastMsg.proposal);
```

### Check Editor Store State

```javascript
// Get editor store
const editorStore = useEditorStore.getState();

// Check pending approval
console.log('Pending approval:', editorStore.pendingApproval);
console.log('Current content:', editorStore.content);
```

## 🎯 Performance Benchmarks

### Expected Timings
- **Proposal generation**: 3-8 seconds
- **Proposal display**: < 100ms
- **Diff rendering**: < 500ms
- **Accept/Apply**: < 50ms
- **WebSocket latency**: < 100ms

### If Slower
- Check network connection
- Verify AWS region (should be eu-west-1)
- Check Bedrock throttling
- Monitor CPU/memory usage

## 📝 Test Results Template

```markdown
## Test Results - [Date]

### Environment
- Browser: [Chrome/Firefox/Edge]
- OS: [Windows 11]
- Services: [All running]

### Test 1: Basic Proposal
- Status: [✅ Pass / ❌ Fail]
- Time: [X seconds]
- Notes: [Any observations]

### Test 2: Rejection
- Status: [✅ Pass / ❌ Fail]
- Notes: [Any observations]

### Test 3: Multiple Proposals
- Status: [✅ Pass / ❌ Fail]
- Notes: [Any observations]

### Issues Found
1. [Issue description]
2. [Issue description]

### Overall Assessment
[Pass/Fail with summary]
```

## 🚨 Common Issues & Fixes

### Issue: "WebSocket not connected"
**Fix**: Restart API server
```powershell
# Close API terminal, then:
.\make.ps1 api-dev
```

### Issue: "AWS credentials expired"
**Fix**: Re-login to AWS
```powershell
.\make.ps1 aws-login
```

### Issue: Proposal appears but Accept doesn't work
**Fix**: Check browser console for errors, verify editor store

### Issue: Diff viewer shows nothing
**Fix**: Check that proposal has both originalContent and newContent

## 🎓 Understanding the Flow

```
User types message
    ↓
ChatPanel.handleSubmit()
    ↓
WebSocket.send({ message, context })
    ↓
Node API receives message
    ↓
Calls Python Bridge
    ↓
Agent.generate_contract_structured()
    ↓
Returns ODCSProposal
    ↓
Converts to ProposalData
    ↓
WebSocket sends: { type: 'proposal', proposal: {...} }
    ↓
useAgentWebSocket receives
    ↓
Stores in currentProposalRef
    ↓
Sends to editor: setPendingApproval()
    ↓
WebSocket sends: { type: 'complete' }
    ↓
Calls finalizeStream(proposal)
    ↓
Chat store adds message with proposal
    ↓
ChatPanel detects lastMessage.proposal
    ↓
Sets currentProposal
    ↓
ProposalPanel renders
    ↓
User clicks Accept
    ↓
Editor updates with newContent
    ↓
Success! ✅
```

## 📞 Need Help?

If tests fail:

1. Check all services are running
2. Review browser console for errors
3. Check terminal logs for Python/Node errors
4. Verify AWS credentials
5. Restart services: `.\make.ps1 web-full`
6. Review documentation in `docs/status/`

## ✨ Next Steps After Testing

Once basic tests pass:

1. Try more complex contracts
2. Test edge cases (very long contracts, special characters)
3. Test error scenarios (invalid YAML, network issues)
4. Test on different browsers
5. Measure performance metrics
6. Document any issues found

---

**Happy Testing! 🎉**

If everything works, you have a fully functional AI-powered ODCS IDE with proposal workflow!
