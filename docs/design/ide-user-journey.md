# ODCS IDE User Journey - Complete Design

## Overview
Professional IDE for creating and editing ODCS DataContracts with AI assistance.

## User Journey

### 1. Welcome Screen (First Time / No Workspace)
**State:** No workspace configured
**Screen:** Welcome with workspace selection

**Elements:**
- Title: "ODCS IDE" (Santander Red)
- Tagline: "An agentic IDE that helps you create ODCS DataContracts"
- Button: "Open workspace" (primary, red)
- Button: "New session" (secondary)
- Recent sessions list (empty or templates)

**Actions:**
- Click "Open workspace" → Select folder → Configure workspace → Show session selector
- Click "New session" → Show template selector modal

---

### 2. Template Selector Modal (When creating new session)
**Trigger:** Click "New session" button
**Modal Content:**

**Templates Available:**
1. **Blank Contract** - Empty ODCS structure
2. **Basic Template** - Minimal required fields
3. **Complete Example** - Full contract with all sections
4. **Batch Processing** - Optimized for batch data
5. **Real-time Streaming** - Streaming data contract
6. **Incremental Load** - Incremental update pattern

**Form:**
- Session name input (required)
- Template selector (radio buttons with descriptions)
- Buttons: "Create & Open" (primary), "Cancel"

**Action:**
- Select template + name → Create session → Open IDE directly

---

### 3. Session Selector (Workspace configured, no active session)
**State:** Workspace configured, choosing session
**Screen:** List of existing sessions

**Elements:**
- Header: "Select Session" or "Recent Sessions"
- Session list with:
  - Session name (clickable)
  - Last modified date
  - Completion percentage (0-100%)
  - Progress bar visual
  - Path/location
- Button: "New Session" (top right)

**Session Card:**
```
[Session Name]                    [75%] ████████░░
Last modified: 2026-01-26 14:30
Path: C:\workspace\sessions\...
```

**Actions:**
- Click session → Load IDE with that session
- Click "New Session" → Template selector modal

---

### 4. Main IDE View (Active Session)
**State:** Session loaded and active
**Layout:** Split view 70/30

#### Left Panel (70% - Editor)
**Top Bar:**
- Session name (editable)
- Completion: 45% [progress bar]
- Buttons: Save | Export | Validate | Close

**Editor:**
- Monaco Editor (VS Code style)
- YAML/JSON syntax highlighting
- Line numbers
- Auto-completion
- Real-time validation indicators
- AI suggestions inline (accept/reject buttons)

**Bottom Status Bar:**
- Line/Column position
- File format (YAML/JSON toggle)
- Validation status: ✓ Valid | ⚠ 3 warnings | ✗ 2 errors

#### Right Panel (30% - AI Chat)
**Header:**
- "AI Assistant"
- Model indicator: Claude Sonnet 4.5

**Chat Area:**
- Scrollable message history
- User messages (right, blue)
- AI messages (left, gray)
- Code suggestions with "Apply" button

**Input:**
- Text input: "Ask AI or describe what you need..."
- Send button
- Quick actions:
  - "Complete this section"
  - "Validate contract"
  - "Suggest improvements"
  - "Explain this field"

---

### 5. AI Interaction Patterns

#### Pattern A: User asks question
```
User: "How do I define a schema for customer data?"
AI: [Explains + shows code example]
    [Apply to Editor] button
```

#### Pattern B: AI suggests changes
```
AI: "I notice you're missing required field 'version'. 
     Would you like me to add it?"
    
    ```yaml
    version: "1.0.0"
    ```
    
    [Apply Change] [Dismiss]
```

#### Pattern C: Validation feedback
```
AI: "Found 2 issues:
     1. Missing 'dataContractSpecification'
     2. Invalid email format in owner
     
     [Fix All] [Show Details]"
```

---

### 6. Session Management

#### Auto-save
- Every 30 seconds
- On validation
- On AI suggestion applied
- Visual indicator: "Saved" | "Saving..."

#### Progress Calculation
```python
completion = (
    (filled_required_fields / total_required_fields) * 0.6 +
    (filled_optional_fields / total_optional_fields) * 0.2 +
    (validation_passed ? 0.2 : 0)
) * 100
```

#### Session Metadata
```json
{
  "id": "20260126_143000_customer-data",
  "name": "customer-data-contract",
  "template": "complete-example",
  "created": "2026-01-26T14:30:00",
  "last_modified": "2026-01-26T15:45:00",
  "completion_percentage": 75,
  "validation_status": "valid",
  "content": { ... }
}
```

---

### 7. Navigation Flow

```
Welcome Screen
    ↓
    ├─→ Open Workspace → Session Selector
    │                         ↓
    │                    Select Session → IDE View
    │                         ↓
    └─→ New Session → Template Selector → IDE View
                                              ↓
                                         [Work on contract]
                                              ↓
                                         Close → Session Selector
```

---

### 8. Key Features

#### Editor Features
- ✅ Syntax highlighting (YAML/JSON)
- ✅ Auto-completion
- ✅ Real-time validation
- ✅ Inline error markers
- ✅ Code folding
- ✅ Search & replace
- ✅ Undo/redo
- ✅ Format document

#### AI Features
- ✅ Contextual suggestions
- ✅ Code generation
- ✅ Validation assistance
- ✅ Best practices recommendations
- ✅ Field explanations
- ✅ Example generation

#### Session Features
- ✅ Auto-save
- ✅ Progress tracking
- ✅ Template-based creation
- ✅ Export (YAML/JSON/PDF)
- ✅ Validation history
- ✅ Session list with search

---

### 9. State Management

#### Session States
1. **No Workspace** → Welcome screen
2. **Workspace Set, No Session** → Session selector
3. **Session Active** → IDE view
4. **Session Closed** → Back to session selector

#### Transitions
- Welcome → Session Selector: After workspace configured
- Session Selector → IDE: After session selected/created
- IDE → Session Selector: Click "Close" button
- Any → Welcome: Click "Change Workspace" in settings

---

### 10. UI Components Hierarchy

```
streamlit_app_ide.py (Main App)
├── welcome_ide.py (Welcome Screen)
│   ├── Workspace selector
│   └── Recent sessions preview
│
├── session_selector.py (NEW - Session List)
│   ├── Session cards with progress
│   ├── Search/filter
│   └── New session button
│
├── template_selector.py (Template Modal)
│   ├── Template cards
│   └── Session name form
│
└── ide_editor.py (Main IDE)
    ├── Top bar (session info, actions)
    ├── Split view
    │   ├── Editor panel (70%)
    │   │   ├── Monaco editor
    │   │   └── Status bar
    │   └── Chat panel (30%)
    │       ├── Message history
    │       ├── Quick actions
    │       └── Input field
    └── AI suggestion overlays
```

---

## Implementation Priority

### Phase 1: Core Flow (Current Sprint)
1. ✅ Welcome screen with workspace selection
2. ✅ Template selector modal
3. 🔄 Session selector screen (NEW)
4. 🔄 IDE view with split layout
5. 🔄 Basic editor integration

### Phase 2: AI Integration
1. Chat panel functionality
2. AI suggestion system
3. Apply/reject suggestions
4. Contextual help

### Phase 3: Advanced Features
1. Real-time validation
2. Progress calculation
3. Export functionality
4. Session search/filter

---

## Technical Notes

### State Variables
```python
st.session_state = {
    "storage_path": str,           # Workspace location
    "storage_configured": bool,    # Workspace ready
    "current_session": dict,       # Active session data
    "session_list": list,          # Available sessions
    "show_template_modal": bool,   # Template selector visible
    "editor_content": str,         # Current ODCS content
    "chat_history": list,          # AI conversation
    "unsaved_changes": bool,       # Dirty flag
    "completion_percentage": int   # 0-100
}
```

### File Structure
```
workspace/
├── .odcs-workspace.json (config)
├── sessions/
│   ├── 20260126_143000_customer-data.json
│   ├── 20260126_150000_transaction-stream.json
│   └── ...
└── exports/
    ├── customer-data.yaml
    └── customer-data.pdf
```

---

## Success Metrics

1. **User can create session in < 30 seconds**
2. **AI suggestions applied in < 5 seconds**
3. **Auto-save works reliably every 30s**
4. **Progress accurately reflects completion**
5. **No data loss on crashes**
6. **Smooth transitions between screens**

---

## Next Steps

1. Create `session_selector.py` component
2. Refactor `streamlit_app_ide.py` for proper state management
3. Integrate Monaco editor or similar
4. Implement AI suggestion system
5. Add progress calculation logic
6. Test complete user journey end-to-end
