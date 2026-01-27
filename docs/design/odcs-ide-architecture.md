# ODCS IDE Architecture

## Overview

Professional VSCode-style IDE for creating and managing ODCS DataContracts with integrated AI assistance.

## User Journey

### 1. Welcome Screen (Storage Configuration)

**First Launch:**
- Clean landing page with ODCS IDE branding
- Storage path configuration required
- Path validation and directory structure creation
- Features showcase

**Subsequent Launches:**
- Recent sessions list with metadata
- Quick actions: New Session, Import, Browse Templates
- Settings access

### 2. Template Selection

**Template Categories:**
- Quick Start: Blank, Basic, Complete
- Use Cases: Batch Processing, Streaming, Incremental
- Custom: User-saved templates

**Template Features:**
- Pre-filled with best practices
- Category-based filtering
- Preview before selection

### 3. IDE Editor (Main Interface)

**Layout:**
```
┌─────────────────────────────────────────────────────────────────┐
│ Session Info | Progress | Export | Home                          │
├──────────────────────────────────────┬──────────────────────────┤
│                                      │                          │
│  Editor (70%)                        │  AI Chat (30%)           │
│  ┌────────────────────────────────┐  │  ┌────────────────────┐ │
│  │ Format: YAML/JSON              │  │  │ Chat History       │ │
│  │ Save | Validate                │  │  │                    │ │
│  ├────────────────────────────────┤  │  │                    │ │
│  │                                │  │  │                    │ │
│  │  Code Editor                   │  │  │                    │ │
│  │  (Syntax highlighting)         │  │  │                    │ │
│  │                                │  │  │                    │ │
│  │                                │  │  └────────────────────┘ │
│  └────────────────────────────────┘  │  Quick Actions:         │
│  ┌────────────────────────────────┐  │  [Suggest] [Explain]   │
│  │ Validation Panel               │  │  [Complete] [Review]   │
│  │ - Errors                       │  │                        │
│  │ - Warnings                     │  │  [Chat Input]          │
│  │ - Suggestions                  │  │  [Send]                │
│  └────────────────────────────────┘  │                        │
└──────────────────────────────────────┴──────────────────────────┘
```

## Components

### Welcome IDE (`welcome_ide.py`)

**Responsibilities:**
- Storage path configuration
- Session management
- Recent sessions display
- Settings dialog

**Key Functions:**
- `render_welcome_ide()` - Main entry point
- `_render_storage_configuration()` - First-time setup
- `_render_session_manager()` - Session list
- `_setup_storage_path()` - Directory creation

### IDE Editor (`ide_editor.py`)

**Responsibilities:**
- Split-pane editor layout
- Code editing with syntax highlighting
- Live validation
- AI chat integration

**Key Functions:**
- `render_ide_editor()` - Main editor
- `_render_editor_pane()` - Editor section
- `_render_validation_panel()` - Validation display
- `_render_chat_pane()` - AI assistant
- `_convert_format()` - YAML ↔ JSON conversion

### Template Selector (`template_selector.py`)

**Responsibilities:**
- Template library management
- Template selection UI
- Custom template loading

**Built-in Templates:**
- Minimal Contract
- Batch Ingestion
- Real-time Streaming
- API Ingestion

### Main IDE App (`streamlit_app_ide.py`)

**Responsibilities:**
- Application orchestration
- View routing
- Session persistence
- Agent initialization

**Views:**
- `welcome` - Landing page
- `template_selector` - Template chooser
- `editor` - Main IDE

## Data Flow

### Session Creation
```
User clicks "New Session"
  → Navigate to template selector
  → User selects template
  → Create session with template content
  → Navigate to editor
  → Initialize AI agent (lazy)
```

### Editing Flow
```
User types in editor
  → Content updates in session state
  → Live validation (if enabled)
  → Display errors/warnings
  → Auto-save every 30 seconds
  → Update session metadata
```

### AI Interaction
```
User sends chat message
  → Add to chat history
  → Include current contract as context
  → Call AI agent
  → Display response
  → Persist chat history with session
```

## Storage Structure

```
workspace/
├── .odcs-workspace.json          # Workspace config
├── sessions/                     # User sessions
│   ├── 20260126_143022.json     # Session metadata
│   ├── 20260126_143022.yaml     # Contract content
│   └── ...
├── templates/                    # Custom templates
│   ├── my-template.yaml
│   └── ...
└── exports/                      # Exported contracts
    ├── contract-v1.yaml
    ├── contract-v1.json
    └── ...
```

## Session Data Model

```python
{
    "id": "20260126_143022",
    "name": "Customer Data Pipeline",
    "created": "2026-01-26T14:30:22",
    "last_modified": "2026-01-26T15:45:10",
    "last_saved": "2026-01-26 15:45:10",
    "content": "apiVersion: v1\nkind: DataContract\n...",
    "format": "yaml",
    "completion_percentage": 65,
    "chat_history": [
        {
            "role": "user",
            "content": "How do I configure scheduling?",
            "timestamp": "2026-01-26T14:35:00"
        },
        {
            "role": "assistant",
            "content": "To configure scheduling...",
            "timestamp": "2026-01-26T14:35:02"
        }
    ],
    "has_unsaved_changes": false
}
```

## AI Agent Integration

### Initialization
- Lazy loading on first chat interaction
- Uses AgentFactory with Bedrock
- Cached in session state

### Context Provision
- Current contract content
- Chat history
- Cursor position (future)
- Section being edited (future)

### Capabilities
- Answer questions about ODCS
- Suggest completions
- Explain sections
- Review contracts
- Generate examples

## Features

### Implemented
- ✅ VSCode-style welcome screen
- ✅ Storage path configuration
- ✅ Session management
- ✅ Template library
- ✅ Split-pane editor
- ✅ YAML/JSON editing
- ✅ Format conversion
- ✅ Live validation
- ✅ AI chat assistant
- ✅ Quick actions
- ✅ Auto-save
- ✅ Session persistence

### Future Enhancements
- 🔄 Syntax highlighting (CodeMirror/Monaco)
- 🔄 Auto-completion
- 🔄 Inline error markers
- 🔄 Section navigator sidebar
- 🔄 Split view (compare contracts)
- 🔄 Version history
- 🔄 Export to PDF
- 🔄 Template marketplace
- 🔄 Collaborative editing
- 🔄 Git integration

## Performance Considerations

### Lazy Loading
- Agent initialized on first use
- Templates loaded on demand
- Sessions loaded individually

### Auto-save Strategy
- 30-second interval
- Only if changes exist
- Background operation
- No UI blocking

### State Management
- Minimal session state
- Content stored separately
- Metadata cached
- Chat history pruned (keep last 50)

## Security

### Storage
- Local filesystem only (for now)
- User-controlled path
- No cloud sync (yet)
- Encrypted storage (future)

### AI Agent
- AWS credentials required
- Bedrock API calls
- No data sent to third parties
- Context limited to current session

## Testing Strategy

### Unit Tests
- Component rendering
- Format conversion
- Validation logic
- Session persistence

### Integration Tests
- End-to-end user flows
- Agent interaction
- Storage operations
- Template loading

### Manual Testing
- User journey validation
- UI/UX review
- Performance testing
- Cross-browser compatibility

## Deployment

### Local Development
```bash
.\make.ps1 run
```

### Production (Future)
- Docker container
- Cloud deployment (AWS/Azure)
- Multi-user support
- Database backend
