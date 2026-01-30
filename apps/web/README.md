# Frontend - React ODCS IDE

Modern React TypeScript application for creating and managing ODCS DataContracts.

## Structure

```
apps/web/src/
├── components/   # React components
├── hooks/        # Custom hooks
├── stores/       # Zustand state management
├── pages/        # Page components
├── lib/          # Utilities
└── styles/       # Global styles
```

## Key Features

- **Code Editor**: Monaco editor with syntax highlighting
- **Live Validation**: Real-time contract validation
- **Diff Viewer**: Visual comparison of changes
- **Project Management**: Create and manage projects
- **AI Integration**: Chat with agent for suggestions
- **Export**: Download contracts as YAML/JSON

## Running

```powershell
# Development
.\make.ps1 web-dev

# Full stack (with API + Python bridge)
.\make.ps1 web-full

# Production build
.\make.ps1 web-build
```

## Code Quality

```powershell
# Check with Biome
.\make.ps1 web-check

# Format with Biome
.\make.ps1 web-format

# Lint with Biome
.\make.ps1 web-lint
```

## Accessibility

Current status: 173 issues found by Biome
- 79 errors (buttons, SVGs, labels)
- 94 warnings (keyboard support, etc.)

See [ACCESSIBILITY.md](../../docs/ACCESSIBILITY.md) for details.

## Components

### ApprovalBanner
- Shows pending agent proposals
- Diff viewer modal
- Accept/reject actions

### CodeEditor
- Monaco editor integration
- Live validation
- Error display

### ProposalPanel
- Modal for reviewing proposals
- Diff comparison
- Accept/reject buttons

### DiffViewer
- Side-by-side diff display
- Change highlighting
- Statistics

## State Management

Using Zustand stores:
- `editor` - Editor state (content, format, dirty)
- `contract` - Contract metadata
- `workspace` - Project/session management

## API Integration

WebSocket connection to Node.js API:
- Real-time updates
- Agent responses
- Project synchronization

## Environment

```bash
VITE_API_URL=http://localhost:3000
VITE_PYTHON_BRIDGE_URL=http://localhost:8000
```

## Build

```powershell
# Development
npm run dev

# Production
npm run build

# Preview
npm run preview
```
