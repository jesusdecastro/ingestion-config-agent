# ODCS Proposal Flow - Visual Diagram

## High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         User Interface                          │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────────────┐  │
│  │  ChatPanel   │  │ ProposalPanel│  │   EditorPanel        │  │
│  │              │  │              │  │                      │  │
│  │ - Messages   │  │ - Diff View  │  │ - YAML/JSON Editor   │  │
│  │ - Input      │  │ - Accept/    │  │ - Syntax Highlight   │  │
│  │ - History    │  │   Reject     │  │ - Validation         │  │
│  └──────┬───────┘  └──────┬───────┘  └──────────┬───────────┘  │
│         │                 │                      │              │
└─────────┼─────────────────┼──────────────────────┼──────────────┘
          │                 │                      │
          │                 │                      │
┌─────────▼─────────────────▼──────────────────────▼──────────────┐
│                      State Management                            │
│  ┌──────────────────┐         ┌──────────────────────────────┐  │
│  │   Chat Store     │         │      Editor Store            │  │
│  │                  │         │                              │  │
│  │ - messages[]     │         │ - content                    │  │
│  │ - streaming      │         │ - pendingApproval            │  │
│  │ - thinking       │         │ - format                     │  │
│  │ - sources[]      │         │ - validation                 │  │
│  └────────┬─────────┘         └──────────┬───────────────────┘  │
│           │                              │                      │
└───────────┼──────────────────────────────┼──────────────────────┘
            │                              │
            │                              │
┌───────────▼──────────────────────────────▼──────────────────────┐
│                    WebSocket Hook                                │
│                                                                  │
│  - Manages WebSocket connection                                 │
│  - Handles message streaming                                    │
│  - Stores proposal temporarily (currentProposalRef)             │
│  - Coordinates between chat and editor stores                   │
│                                                                  │
└────────────────────────────┬─────────────────────────────────────┘
                             │
                             │ WebSocket
                             │
┌────────────────────────────▼─────────────────────────────────────┐
│                      Node.js API Server                          │
│  ┌────────────────────────────────────────────────────────────┐ │
│  │              WebSocket Handler                             │ │
│  │                                                            │ │
│  │  1. Receive message + context                             │ │
│  │  2. Call Python Bridge                                    │ │
│  │  3. Stream response chunks                                │ │
│  │  4. Send proposal (if exists)                             │ │
│  │  5. Send complete signal                                  │ │
│  └────────────────────────┬───────────────────────────────────┘ │
└───────────────────────────┼─────────────────────────────────────┘
                            │ HTTP
                            │
┌───────────────────────────▼─────────────────────────────────────┐
│                    Python Bridge (FastAPI)                       │
│  ┌────────────────────────────────────────────────────────────┐ │
│  │              /api/chat Endpoint                            │ │
│  │                                                            │ │
│  │  1. Detect generation request                             │ │
│  │  2. Call agent.generate_contract_structured()             │ │
│  │  3. Convert ODCSProposal → ProposalData                   │ │
│  │  4. Return ChatResponse with proposal                     │ │
│  └────────────────────────┬───────────────────────────────────┘ │
└───────────────────────────┼─────────────────────────────────────┘
                            │
                            │
┌───────────────────────────▼─────────────────────────────────────┐
│                      ODCS Agent (Strands)                        │
│  ┌────────────────────────────────────────────────────────────┐ │
│  │         generate_contract_structured()                     │ │
│  │                                                            │ │
│  │  1. Build enhanced prompt with context                    │ │
│  │  2. Call agent.structured_output(ODCSProposal, prompt)    │ │
│  │  3. Validate generated YAML                               │ │
│  │  4. Return ODCSProposal                                   │ │
│  └────────────────────────┬───────────────────────────────────┘ │
└───────────────────────────┼─────────────────────────────────────┘
                            │
                            │
┌───────────────────────────▼─────────────────────────────────────┐
│                    AWS Bedrock (Claude 4.5)                      │
│                                                                  │
│  - Receives structured output request                           │
│  - Generates ODCS contract in YAML                              │
│  - Returns structured ODCSProposal                              │
│                                                                  │
└──────────────────────────────────────────────────────────────────┘
```

## Detailed Message Flow

### 1. User Sends Generation Request

```
User: "Create a customer data pipeline contract"
  │
  ├─> ChatPanel.handleSubmit()
  │     │
  │     ├─> chatStore.addMessage({ role: 'user', content: ... })
  │     │
  │     └─> useAgentWebSocket.sendMessage(input)
  │           │
  │           └─> WebSocket.send({ message, context: editorContent })
  │
  └─> Input cleared, waiting for response
```

### 2. WebSocket Handler Processes Request

```
Node API receives WebSocket message
  │
  ├─> Parse { message, context }
  │
  ├─> Send acknowledgment: { type: 'stream', content: '🤔 Thinking...' }
  │
  ├─> Call pythonBridge.chat({ message, context })
  │     │
  │     └─> HTTP POST to Python Bridge
  │
  └─> Wait for response
```

### 3. Python Bridge Detects Generation Request

```
Python Bridge /api/chat endpoint
  │
  ├─> Detect generation keywords: "create", "generate", "make"
  │
  ├─> Call agent.generate_contract_structured(message, context)
  │     │
  │     ├─> Build enhanced prompt with ODCS requirements
  │     │
  │     ├─> Call agent.structured_output(ODCSProposal, prompt)
  │     │     │
  │     │     └─> Bedrock generates YAML contract
  │     │
  │     ├─> Validate YAML syntax
  │     │
  │     ├─> Validate against ODCS schema
  │     │
  │     └─> Return ODCSProposal {
  │           content: "metadata:\n  id: ...",
  │           reason: "Created complete contract...",
  │           format: "yaml",
  │           validation_passed: true
  │         }
  │
  ├─> Convert to ProposalData {
  │     newContent: proposal.content,
  │     reason: proposal.reason,
  │     originalContent: request.context
  │   }
  │
  └─> Return ChatResponse {
        response: "✅ I've generated a valid ODCS contract...",
        proposal: ProposalData
      }
```

### 4. WebSocket Streams Response

```
Node API receives ChatResponse
  │
  ├─> Send source documents (if any)
  │   └─> { type: 'sources', sources: [...] }
  │
  ├─> Stream response in chunks
  │   ├─> { type: 'stream', content: "✅ I've generated" }
  │   ├─> { type: 'stream', content: " a valid ODCS" }
  │   └─> { type: 'stream', content: " contract..." }
  │
  ├─> Send proposal
  │   └─> { type: 'proposal', proposal: {
  │         newContent: "metadata:\n...",
  │         reason: "Created complete contract...",
  │         originalContent: "..."
  │       }}
  │
  └─> Send complete signal
      └─> { type: 'complete' }
```

### 5. WebSocket Hook Handles Messages

```
useAgentWebSocket receives messages
  │
  ├─> type: 'stream'
  │   └─> chatStore.appendStreamContent(content)
  │
  ├─> type: 'sources'
  │   └─> chatStore.setSourceDocuments(sources)
  │
  ├─> type: 'proposal'  ⭐ KEY STEP
  │   ├─> currentProposalRef.current = message.proposal
  │   └─> editorStore.setPendingApproval({
  │         ...message.proposal,
  │         timestamp: Date.now()
  │       })
  │
  └─> type: 'complete'  ⭐ KEY STEP
      ├─> chatStore.finalizeStream(currentProposalRef.current)
      │     │
      │     └─> Creates message with proposal attached
      │
      └─> currentProposalRef.current = null
```

### 6. Chat Store Finalizes Message

```
chatStore.finalizeStream(proposal)
  │
  ├─> Build message object:
  │   {
  │     role: 'assistant',
  │     content: currentStreamContent,
  │     proposal: proposal,  ⭐ Proposal included here
  │     thoughtProcess: currentThoughtProcess,
  │     sourceDocuments: currentSourceDocuments
  │   }
  │
  ├─> chatStore.addMessage(message)
  │     │
  │     └─> Adds to messages[] array
  │
  └─> Reset streaming state
```

### 7. ChatPanel Detects Proposal

```
ChatPanel useEffect watches messages
  │
  ├─> lastMessage = messages[messages.length - 1]
  │
  ├─> Check: lastMessage?.role === 'assistant' && lastMessage.proposal
  │     │
  │     └─> TRUE ✅
  │
  └─> setCurrentProposal({
        id: lastMessage.id,
        newContent: lastMessage.proposal.newContent,
        originalContent: lastMessage.proposal.originalContent,
        reason: lastMessage.proposal.reason,
        timestamp: new Date(lastMessage.timestamp)
      })
```

### 8. ProposalPanel Displays

```
ProposalPanel renders
  │
  ├─> Show modal with backdrop
  │
  ├─> Display reason in header
  │
  ├─> Render DiffViewer
  │   ├─> oldContent: proposal.originalContent
  │   └─> newContent: proposal.newContent
  │
  └─> Show Accept/Reject buttons
```

### 9. User Accepts Proposal

```
User clicks "Accept Changes"
  │
  ├─> ProposalPanel.handleAccept()
  │     │
  │     └─> ChatPanel.handleAcceptProposal(proposal)
  │           │
  │           ├─> editorStore.setContent(proposal.newContent)
  │           │     │
  │           │     └─> Editor updates with ODCS YAML
  │           │
  │           ├─> setCurrentProposal(null)
  │           │     │
  │           │     └─> ProposalPanel dismisses
  │           │
  │           └─> chatStore.addMessage({
  │                 role: 'user',
  │                 content: '✅ Changes accepted and applied'
  │               })
  │
  └─> Success! Editor now has ODCS contract
```

## Key Components

### ODCSProposal (Python)

```python
class ODCSProposal(BaseModel):
    content: str          # Raw YAML contract
    reason: str           # Explanation (1-2 sentences)
    format: Literal["yaml", "json"]
    validation_passed: bool
```

### ProposalData (TypeScript)

```typescript
interface ProposalData {
  newContent: string;      // Generated YAML
  originalContent: string; // Previous editor content
  reason: string;          // Explanation
}
```

### ChatMessage (TypeScript)

```typescript
interface ChatMessage {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  timestamp: number;
  proposal?: ProposalData;  // ⭐ Optional proposal
  thoughtProcess?: string;
  sourceDocuments?: SourceDocument[];
}
```

## Critical Fix Points

### Before Fix ❌

```typescript
// Proposal went only to editor, not chat
case 'proposal':
  setPendingApproval(message.proposal);
  break;

case 'complete':
  finalizeStream();  // No proposal passed
  break;

// Chat never received proposal
if (lastMessage?.proposal) {  // Always false
  setCurrentProposal(...);
}
```

### After Fix ✅

```typescript
// Proposal stored temporarily
const currentProposalRef = useRef<AgentMessage['proposal'] | null>(null);

case 'proposal':
  currentProposalRef.current = message.proposal;  // Store
  setPendingApproval({ ...message.proposal, timestamp: Date.now() });
  break;

case 'complete':
  finalizeStream(currentProposalRef.current || undefined);  // Pass to chat
  currentProposalRef.current = null;
  break;

// Chat receives proposal
if (lastMessage?.proposal) {  // Now true!
  setCurrentProposal(...);
}
```

## State Flow Summary

```
┌─────────────────────────────────────────────────────────────┐
│                    Proposal Lifecycle                       │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  1. Generated    → ODCSProposal (Python)                   │
│  2. Converted    → ProposalData (Python Bridge)            │
│  3. Sent         → WebSocket message                       │
│  4. Stored       → currentProposalRef (Hook)               │
│  5. Displayed    → Editor pendingApproval                  │
│  6. Finalized    → Chat message with proposal              │
│  7. Detected     → ChatPanel useEffect                     │
│  8. Shown        → ProposalPanel modal                     │
│  9. Accepted     → Editor content updated                  │
│  10. Completed   → Proposal dismissed                      │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```
