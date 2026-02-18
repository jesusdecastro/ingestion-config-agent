# ODCS Proposal Flow Fix - 2026-01-30

## Problem Summary

The agent was successfully generating ODCS contract proposals using `generate_contract_structured()`, but the proposals were not appearing in the chat interface for user acceptance/rejection.

## Root Cause Analysis

### The Flow (Before Fix)

1. ✅ **Agent** (`backend/agent/odcs_agent.py`): 
   - Generates `ODCSProposal` with structured output
   - Contains: `content` (YAML), `reason`, `format`, `validation_passed`

2. ✅ **Python Bridge** (`apps/api/python_bridge.py`):
   - Converts to `ProposalData` model
   - Maps: `content` → `newContent`, adds `originalContent`, keeps `reason`

3. ✅ **API Routes** (`apps/api/src/routes/agent.ts`):
   - Sends proposal via WebSocket with `type: 'proposal'`

4. ❌ **WebSocket Hook** (`apps/web/src/hooks/useAgentWebSocket.ts`):
   - Received proposal but only sent to `setPendingApproval` (editor store)
   - Did NOT pass proposal to `finalizeStream()` for chat message

5. ❌ **Chat Panel** (`apps/web/src/components/ChatPanel.tsx`):
   - Expected proposal in chat message: `lastMessage.proposal`
   - Never received it because it wasn't included in the finalized message

### The Disconnect

```typescript
// WebSocket received proposal
case 'proposal':
  setPendingApproval(message.proposal);  // ❌ Only editor, not chat
  break;

case 'complete':
  finalizeStream();  // ❌ No proposal passed
  break;

// Chat Panel expected
if (lastMessage?.proposal) {  // ❌ Never true
  setCurrentProposal(...);
}
```

## Solution Implemented

### 1. Store Proposal in WebSocket Hook

Added `currentProposalRef` to temporarily store the proposal until stream completes:

```typescript
const currentProposalRef = useRef<AgentMessage['proposal'] | null>(null);

case 'proposal':
  currentProposalRef.current = message.proposal;  // ✅ Store for later
  setPendingApproval({ ...message.proposal, timestamp: Date.now() });
  break;

case 'complete':
  finalizeStream(currentProposalRef.current || undefined);  // ✅ Pass to chat
  currentProposalRef.current = null;
  break;
```

### 2. Enhanced Chat Store

Updated `finalizeStream` to properly handle optional proposal:

```typescript
finalizeStream: (proposal) => {
  const message = {
    role: 'assistant' as const,
    content: currentStreamContent,
    thoughtProcess: currentThoughtProcess || undefined,
    sourceDocuments: currentSourceDocuments.length > 0 ? currentSourceDocuments : undefined,
  };
  
  // Only add proposal if it exists
  if (proposal) {
    Object.assign(message, { proposal });
  }
  
  get().addMessage(message);
}
```

## Complete Flow (After Fix)

```
User: "Create a customer data pipeline"
  ↓
WebSocket: Send message with context
  ↓
Python Bridge: Detect generation request
  ↓
Agent: generate_contract_structured()
  ↓ Returns ODCSProposal
Python Bridge: Convert to ProposalData
  ↓
API Routes: Send via WebSocket
  ↓ type: 'stream' (response text)
  ↓ type: 'proposal' (ODCS contract)
  ↓ type: 'complete'
WebSocket Hook:
  - Store proposal in ref
  - Send to editor (setPendingApproval)
  - Pass to finalizeStream()
  ↓
Chat Store: Add message with proposal
  ↓
Chat Panel: Detect lastMessage.proposal
  ↓
ProposalPanel: Show Accept/Reject buttons
  ↓
User: Click Accept
  ↓
Editor: Update content with newContent
```

## Files Modified

1. `apps/web/src/hooks/useAgentWebSocket.ts`
   - Added `currentProposalRef` to store proposal temporarily
   - Modified `proposal` case to store in ref
   - Modified `complete` case to pass proposal to `finalizeStream()`

2. `apps/web/src/stores/chat.ts`
   - Enhanced `finalizeStream()` to conditionally add proposal to message

## Testing Checklist

- [ ] Start full stack: `.\make.ps1 web-full`
- [ ] Open web app: http://localhost:5173
- [ ] Send generation request: "Create a customer data pipeline contract"
- [ ] Verify proposal appears in chat with Accept/Reject buttons
- [ ] Click Accept and verify editor updates with ODCS content
- [ ] Click Reject and verify proposal dismisses
- [ ] Test with validation errors (invalid contract)
- [ ] Test with multiple proposals in same session

## Related Components

### Agent Generation
- `backend/agent/odcs_agent.py::generate_contract_structured()`
- `backend/models/agent_models.py::ODCSProposal`

### API Layer
- `apps/api/python_bridge.py::chat_endpoint()`
- `apps/api/src/routes/agent.ts::WebSocket handler`

### Frontend
- `apps/web/src/hooks/useAgentWebSocket.ts`
- `apps/web/src/stores/chat.ts`
- `apps/web/src/components/ChatPanel.tsx`
- `apps/web/src/components/ProposalPanel.tsx`

## Future Improvements

1. **Proposal History**: Store all proposals for session review
2. **Diff Preview**: Show before/after comparison in proposal panel
3. **Partial Acceptance**: Allow accepting specific sections
4. **Validation Feedback**: Show validation errors inline in proposal
5. **Proposal Versioning**: Track proposal iterations

## Notes

- The agent was working correctly all along
- The issue was purely in the frontend state management
- Proposals now flow through both editor store (for immediate display) and chat store (for history)
- This maintains backward compatibility with existing proposal handling
