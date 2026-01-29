# Agent-IDE Streaming Architecture Analysis

**Date**: 2026-01-29  
**Purpose**: Analyze how production IDEs implement AI agent streaming to identify gaps in our current implementation

## Executive Summary

After researching GitHub Copilot, Cursor, and VS Code LSP architecture, key patterns emerge that explain why our current agent-IDE integration may not be working optimally. The critical insight: **successful agent integrations use streaming protocols with incremental updates, not request-response patterns**.

## Key Architectural Patterns

### 1. Language Server Protocol (LSP) Foundation

**What it is**: JSON-RPC based protocol for bidirectional communication between IDE and language services.

**Key characteristics**:
- **Bidirectional**: Both client and server can initiate messages
- **Streaming**: Supports notifications and partial results
- **Stateful**: Maintains connection and context across requests
- **Event-driven**: IDE sends events (file changes, cursor position), server responds with updates

**Reference**: [LSP in VS Code Extension](https://symflower.com/en/company/blog/2022/lsp-in-vscode-extension/)

### 2. GitHub Copilot Architecture

#### Completions (Ghost Text)

**Process**:
1. **Node.js Agent Process** (`copilot-language-server.exe`)
2. Communicates via **LSP protocol** with VS Code/Visual Studio
3. Collates context from workspace
4. Makes web requests to GitHub proxy
5. Streams responses back to IDE

**Key insight**: Separate process using LSP for communication, not HTTP REST API.

**Reference**: [Building GitHub Copilot into Visual Studio](https://devblogs.microsoft.com/dotnet/building-github-copilot-into-visual-studio/)

#### Chat Integration

**Architecture**:
- **Separate .NET 8 processes** for chat functionality
- **Local indexing** of workspace for context
- **Streaming responses** in chunks for real-time display
- **One round trip per prompt** but with streaming chunks

**Flow**:
```
User Prompt → Local Context Gathering → Tokenization → 
GitHub Proxy → OpenAI Model → Streaming Response → 
VS Code Display (incremental)
```

**Critical detail**: "The model's output is typically **streamed back** to the Copilot proxy in chunks."

**Reference**: [GitHub Copilot Chat: Life of a Prompt](https://devblogs.microsoft.com/all-things-azure/github-copilot-chat-explained-the-life-of-a-prompt/)

### 3. Cursor IDE Agent Mode

**Key features**:
- **Multi-agent architecture** (8 agents in parallel in Cursor 2.0)
- **Inline edits with diffs** and selective apply
- **Preview-before-apply** for repo-wide changes
- **Agent mode** with guardrails and approvals
- **Sub-30 second response times** (4x faster than previous)

**Critical insight**: Agents work **autonomously** with **incremental updates** to IDE, not batch operations.

**Reference**: [Cursor AI Review 2025](https://skywork.ai/blog/cursor-ai-review-2025-agent-refactors-privacy/)

## Our Current Architecture vs. Industry Standard

### Our Current Implementation

```
React Frontend (port 5173)
    ↓ HTTP REST
Node.js API (port 3000)
    ↓ HTTP REST
Python Bridge (port 8000)
    ↓ Function calls
Strands Agent (in-process)
    ↓ Bedrock API
AWS Bedrock Claude
```

**Problems identified**:
1. **Request-response pattern**: No streaming
2. **HTTP REST**: Not designed for real-time updates
3. **No LSP**: Missing standard protocol for IDE communication
4. **Batch updates**: Agent generates complete response before sending
5. **No incremental diffs**: All-or-nothing updates

### Industry Standard Pattern

```
IDE Extension/Client
    ↓ LSP (JSON-RPC over stdio/websocket)
Language Server Process
    ↓ Streaming API
LLM Service (with streaming)
    ↓ Server-Sent Events (SSE)
IDE (incremental updates)
```

**Advantages**:
1. **Bidirectional communication**: IDE can send events, server can push updates
2. **Streaming protocol**: Partial results displayed immediately
3. **Event-driven**: Responds to file changes, cursor position, etc.
4. **Incremental updates**: Diffs applied as they're generated
5. **Stateful connection**: Maintains context across interactions

## Critical Gaps in Our Implementation

### 1. No Streaming Support

**Problem**: Our agent generates complete response, then sends it all at once.

**Industry standard**: Stream tokens/chunks as they're generated.

**Impact**: 
- Long wait times for users
- No progress indication
- Can't cancel mid-generation
- Poor UX for large responses

### 2. HTTP REST Instead of LSP/WebSocket

**Problem**: HTTP request-response doesn't support server-initiated updates.

**Industry standard**: LSP over stdio/websocket or Server-Sent Events (SSE).

**Impact**:
- Can't push updates to IDE
- Must poll for changes
- No real-time collaboration
- Higher latency

### 3. No Incremental Diff Application

**Problem**: Agent proposes entire file changes, not incremental diffs.

**Industry standard**: Stream diffs line-by-line with preview and selective apply.

**Impact**:
- All-or-nothing acceptance
- Can't review changes incrementally
- Harder to understand what changed
- Risk of overwriting user edits

### 4. No Event-Driven Context Updates

**Problem**: Agent doesn't receive file change events, cursor position, etc.

**Industry standard**: IDE sends events to language server continuously.

**Impact**:
- Stale context
- Must manually refresh
- Can't provide contextual suggestions
- Slower response times

## Recommended Architecture Changes

### Phase 1: Add Streaming Support

**Goal**: Stream agent responses incrementally.

**Implementation**:
1. Replace HTTP REST with **Server-Sent Events (SSE)** or **WebSocket**
2. Modify Python bridge to stream Bedrock responses
3. Update React frontend to display streaming text
4. Add progress indicators and cancel support

**Technologies**:
- FastAPI SSE support
- React streaming hooks
- Bedrock streaming API

### Phase 2: Implement LSP-Like Protocol

**Goal**: Bidirectional communication between IDE and agent.

**Implementation**:
1. Define JSON-RPC protocol for agent-IDE communication
2. Implement WebSocket server in Python bridge
3. Add event handlers for file changes, cursor position
4. Support notifications and partial results

**Technologies**:
- WebSocket (FastAPI/Starlette)
- JSON-RPC 2.0 protocol
- React WebSocket client

### Phase 3: Incremental Diff Application

**Goal**: Apply changes line-by-line with preview.

**Implementation**:
1. Generate diffs instead of complete files
2. Stream diffs as they're generated
3. Add diff viewer with selective apply
4. Support undo/redo for each diff chunk

**Technologies**:
- diff-match-patch library
- Monaco Editor diff viewer
- React state management for diffs

### Phase 4: Event-Driven Context

**Goal**: Keep agent context synchronized with IDE state.

**Implementation**:
1. Send file change events to agent
2. Update context on cursor position changes
3. Invalidate cache on workspace changes
4. Provide real-time suggestions

**Technologies**:
- File system watchers
- Debounced event handlers
- Context caching strategy

## Technical Implementation Details

### Streaming with Bedrock

Bedrock supports streaming via `invoke_model_with_response_stream`:

```python
response = bedrock_runtime.invoke_model_with_response_stream(
    modelId="anthropic.claude-sonnet-4-5-v1:0",
    body=json.dumps(request_body)
)

for event in response['body']:
    chunk = json.loads(event['chunk']['bytes'])
    if chunk['type'] == 'content_block_delta':
        yield chunk['delta']['text']
```

### Server-Sent Events in FastAPI

```python
from fastapi.responses import StreamingResponse

@app.post("/agent/stream")
async def stream_agent_response(request: AgentRequest):
    async def generate():
        async for chunk in agent.stream_response(request):
            yield f"data: {json.dumps(chunk)}\n\n"
    
    return StreamingResponse(generate(), media_type="text/event-stream")
```

### React Streaming Consumer

```typescript
const eventSource = new EventSource('/agent/stream');

eventSource.onmessage = (event) => {
    const chunk = JSON.parse(event.data);
    setResponse(prev => prev + chunk.text);
};
```

### WebSocket for Bidirectional Communication

**Server (Python)**:
```python
@app.websocket("/agent/ws")
async def agent_websocket(websocket: WebSocket):
    await websocket.accept()
    while True:
        data = await websocket.receive_json()
        response = await agent.process(data)
        await websocket.send_json(response)
```

**Client (React)**:
```typescript
const ws = new WebSocket('ws://localhost:8000/agent/ws');

ws.onmessage = (event) => {
    const response = JSON.parse(event.data);
    handleAgentResponse(response);
};

ws.send(JSON.stringify({ type: 'file_change', path: 'file.py' }));
```

## Comparison Table

| Feature | Our Current | GitHub Copilot | Cursor | Recommendation |
|---------|-------------|----------------|--------|----------------|
| **Protocol** | HTTP REST | LSP (JSON-RPC) | LSP + Custom | WebSocket + JSON-RPC |
| **Streaming** | ❌ No | ✅ Yes | ✅ Yes | ✅ Implement SSE/WS |
| **Bidirectional** | ❌ No | ✅ Yes | ✅ Yes | ✅ Add WebSocket |
| **Incremental Updates** | ❌ No | ✅ Yes | ✅ Yes | ✅ Stream diffs |
| **Event-Driven** | ❌ No | ✅ Yes | ✅ Yes | ✅ File watchers |
| **Diff Preview** | ❌ No | ✅ Yes | ✅ Yes | ✅ Monaco diff |
| **Selective Apply** | ❌ No | ✅ Yes | ✅ Yes | ✅ Chunk-level |
| **Cancel Support** | ❌ No | ✅ Yes | ✅ Yes | ✅ With streaming |
| **Progress Indication** | ❌ No | ✅ Yes | ✅ Yes | ✅ With streaming |

## Root Cause Analysis

### Why Our Current Approach Doesn't Work

1. **Architectural Mismatch**: We're using web app patterns (HTTP REST) for IDE functionality (requires LSP/streaming)

2. **Synchronous Mindset**: Request-response pattern doesn't match agent workflow (long-running, incremental)

3. **Missing Protocols**: No standard protocol for IDE-agent communication (LSP is industry standard)

4. **Batch Processing**: Agent generates complete response before sending (should stream)

5. **No State Management**: Each request is independent (should maintain context)

## Action Items

### Immediate (Week 1)

- [ ] Implement SSE streaming in Python bridge
- [ ] Add Bedrock streaming support
- [ ] Update React frontend for streaming display
- [ ] Add progress indicators

### Short-term (Weeks 2-4)

- [ ] Replace HTTP REST with WebSocket
- [ ] Implement JSON-RPC protocol
- [ ] Add file change event handlers
- [ ] Support bidirectional communication

### Medium-term (Weeks 5-8)

- [ ] Generate incremental diffs
- [ ] Add Monaco diff viewer
- [ ] Implement selective apply
- [ ] Support undo/redo

### Long-term (Weeks 9-12)

- [ ] Full LSP compliance
- [ ] Event-driven context updates
- [ ] Real-time suggestions
- [ ] Multi-agent orchestration

## Conclusion

Our current HTTP REST architecture is fundamentally incompatible with how modern AI-powered IDEs work. The industry standard is:

1. **Streaming protocols** (LSP, WebSocket, SSE)
2. **Incremental updates** (diffs, not full files)
3. **Event-driven** (file changes, cursor position)
4. **Bidirectional** (IDE and agent both initiate)

To fix our agent-IDE integration, we need to:

1. **Add streaming** (Phase 1 - critical)
2. **Implement WebSocket** (Phase 2 - important)
3. **Generate diffs** (Phase 3 - important)
4. **Event-driven context** (Phase 4 - nice-to-have)

The good news: Bedrock supports streaming, FastAPI supports SSE/WebSocket, and React can consume both. We have all the pieces - we just need to wire them correctly.

## References

1. [LSP in VS Code Extension](https://symflower.com/en/company/blog/2022/lsp-in-vscode-extension/)
2. [Building GitHub Copilot into Visual Studio](https://devblogs.microsoft.com/dotnet/building-github-copilot-into-visual-studio/)
3. [GitHub Copilot Chat: Life of a Prompt](https://devblogs.microsoft.com/all-things-azure/github-copilot-chat-explained-the-life-of-a-prompt/)
4. [Cursor AI Review 2025](https://skywork.ai/blog/cursor-ai-review-2025-agent-refactors-privacy/)
5. [Language Server Protocol Overview](https://learn.microsoft.com/en-us/visualstudio/extensibility/language-server-protocol)
