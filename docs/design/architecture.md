# ODCS IDE Architecture

Modern monorepo for AI-powered ODCS DataContract generation.

## Repository Structure

```
odcs-ide/
├── apps/
│   ├── web/              # React frontend (Vite + TypeScript)
│   └── api/              # Node.js API (Fastify + WebSocket)
├── backend/              # Python AI backend
│   ├── agent/            # Strands Agent implementation
│   ├── models/           # Pydantic ODCS models
│   ├── rag/              # RAG knowledge base
│   ├── storage/          # Data persistence
│   ├── templates/        # Template management
│   ├── tests/            # Python tests
│   └── scripts/          # Utility scripts
├── packages/
│   └── shared/           # Shared TypeScript types
├── data/
│   ├── knowledge_base/   # RAG documents and FAISS index
│   └── templates/        # ODCS contract templates
├── docs/
│   ├── development/      # Development guides
│   └── guides/           # User guides
├── .kiro/
│   └── steering/         # AI assistant rules
└── make.ps1              # Build automation

```

## Technology Stack

### Frontend (apps/web)
- **React 18** + TypeScript
- **Vite** - Build tool
- **TailwindCSS** - Styling
- **Monaco Editor** - Code editor
- **Zustand** - State management
- **React Query** - Data fetching
- **Biome** - Linting & formatting

### API Layer (apps/api)
- **Fastify** - Web framework
- **WebSocket** - Real-time communication
- **TypeScript** - Type safety
- **Zod** - Runtime validation

### Backend (backend/)
- **Python 3.11+**
- **AWS Bedrock** - Claude Sonnet 4.5
- **Strands Agents** - AI orchestration
- **FastAPI** - Python bridge API
- **Pydantic** - Data validation
- **FAISS** - Vector search

## Data Flow

```
┌─────────────┐
│   Browser   │
│   (React)   │
└──────┬──────┘
       │ WebSocket
       ▼
┌─────────────┐
│  Node.js    │
│  API        │
│  (Fastify)  │
└──────┬──────┘
       │ HTTP
       ▼
┌─────────────┐
│  Python     │
│  Bridge     │
│  (FastAPI)  │
└──────┬──────┘
       │
       ▼
┌─────────────┐
│  Strands    │
│  Agent      │
└──────┬──────┘
       │
       ▼
┌─────────────┐
│  AWS        │
│  Bedrock    │
│  (Claude)   │
└─────────────┘
```

## Key Features

### 1. AI-Powered Contract Generation
- Natural language to ODCS DataContract
- Context-aware suggestions
- Industry-specific templates
- Real-time validation

### 2. RAG Knowledge Base
- ODCS schemas and examples
- Best practices documentation
- Semantic search with FAISS
- Automatic context injection

### 3. Project Management
- Local filesystem storage
- Project organization
- Contract versioning
- Export in multiple formats

### 4. Real-time Collaboration
- WebSocket communication
- Live validation feedback
- Streaming AI responses
- Auto-save functionality

## Development Workflow

### Setup
```powershell
# Install dependencies
.\make.ps1 install
.\make.ps1 web-install

# Configure AWS
.\make.ps1 aws-login

# Validate setup
.\make.ps1 validate
```

### Running
```powershell
# Full stack
.\make.ps1 web-full

# Individual services
.\make.ps1 web-dev        # Frontend only
.\make.ps1 api-dev        # API only
.\make.ps1 python-bridge  # Backend only
```

### Testing
```powershell
# Python tests
.\make.ps1 test
.\make.ps1 test-coverage

# Frontend tests
cd apps/web
pnpm test
```

### Code Quality
```powershell
# Python
.\make.ps1 format
.\make.ps1 lint

# Frontend
cd apps/web
pnpm check:fix
pnpm format
```

## Deployment

### Production Build
```powershell
# Build frontend
.\make.ps1 web-build

# Output: apps/web/dist/
```

### Environment Variables

**Backend (.env)**
```bash
# Configure with your AWS settings
AWS_PROFILE=your-aws-profile
AWS_REGION=your-region
BEDROCK_MODEL_ID=your-model-id
```

**API (apps/api/.env)**
```bash
PORT=3000
PYTHON_BRIDGE_URL=http://localhost:8000
CORS_ORIGIN=http://localhost:5173
```

**Web (apps/web/.env)**
```bash
VITE_API_URL=http://localhost:3000
```

## Architecture Decisions

### Why Monorepo?
- **Atomic changes**: Update frontend + backend together
- **Code sharing**: Shared TypeScript types
- **Simplified CI/CD**: Single build pipeline
- **Better DX**: One repo to clone and run

### Why Three Layers?
1. **React (Web)**: Rich UI, Monaco editor, real-time updates
2. **Node.js (API)**: WebSocket handling, request routing
3. **Python (Backend)**: AI/ML libraries, AWS Bedrock integration

### Why Strands Agents?
- **Structured output**: No infinite loops
- **Tool orchestration**: Clean separation of concerns
- **AWS Bedrock integration**: Native support
- **Type safety**: Pydantic models

### Why FAISS?
- **Fast**: Millisecond search over thousands of documents
- **Offline**: No external dependencies
- **Scalable**: Handles large knowledge bases
- **Simple**: Easy to integrate and maintain

## Security

- **No secrets in code**: Environment variables only
- **AWS SSO**: Secure authentication
- **Input validation**: Pydantic + Zod
- **CORS**: Restricted origins
- **No PII logging**: Sanitized logs

## Performance

- **Frontend**: < 3s load time
- **API**: < 100ms response time
- **AI Generation**: < 30s for contracts
- **RAG Search**: < 50ms for retrieval

## Monitoring

- **Logs**: Structured JSON logging
- **Errors**: Correlation IDs for tracing
- **Metrics**: Response times, error rates
- **Health checks**: `/health` endpoints

## Contributing

1. Follow conventional commits
2. Run tests before committing
3. Update documentation
4. Use `make.ps1` commands
5. Keep PRs focused and small

## License

Proprietary - Santander
