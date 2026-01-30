# ODCS DataContract IDE - Architecture

## Overview

Modern monorepo with React frontend, Node.js API, and Python backend for AI-powered ODCS DataContract generation.

```
User Browser (React)
    ↓ WebSocket
Node.js API (Fastify)
    ↓ HTTP
Python Bridge (FastAPI)
    ↓
Strands Agent
    ↓
AWS Bedrock (Claude Sonnet 4.5)
```

## Directory Structure

```
.
├── apps/
│   ├── api/              # Node.js API server (Fastify) + Python bridge
│   │   ├── src/          # TypeScript source
│   │   └── python_bridge.py  # FastAPI bridge to Python agent
│   └── web/              # React TypeScript frontend (Vite)
│       └── src/
│           ├── components/   # React components
│           ├── hooks/        # Custom hooks
│           ├── stores/       # Zustand state management
│           └── pages/        # Page components
├── backend/              # Python backend
│   ├── agent/            # Strands Agent implementation
│   ├── models/           # Pydantic ODCS models
│   ├── rag/              # RAG knowledge base system
│   ├── storage/          # Storage abstraction (local/S3)
│   ├── templates/        # Template management
│   ├── scripts/          # Utility scripts
│   └── tests/            # All tests (unit, integration, property)
├── packages/shared/      # Shared TypeScript types
├── data/                 # Data files (templates, knowledge base)
└── docs/                 # Documentation
```

## Technology Stack

### Frontend
- React 18 + TypeScript
- Vite (build tool)
- TailwindCSS (styling)
- Monaco Editor (code editor)
- Zustand (state management)
- Biome (linting + formatting)

### Backend (Node.js)
- Fastify (web framework)
- WebSocket support
- TypeScript

### Backend (Python)
- FastAPI (API framework)
- Strands Agents (AI orchestration)
- AWS Bedrock (Claude Sonnet 4.5)
- Pydantic (data validation)
- FAISS (vector search)
- Hypothesis (property-based testing)

## Key Components

### Agent (backend/agent/)
- Strands Agent implementation
- Tool coordination
- Context management
- LLM orchestration

### Models (backend/models/)
- ODCS Pydantic models
- Data validation
- Schema definitions

### RAG (backend/rag/)
- Vector search (FAISS)
- Document retrieval
- Semantic search
- Knowledge base management

### Storage (backend/storage/)
- Abstracted storage layer
- Local file support
- S3 support (production)

### Frontend (apps/web/)
- React components
- State management (Zustand)
- WebSocket integration
- Code editor (Monaco)

## API Endpoints

### Python Bridge (Port 8000)
- `GET /health` - Health check
- `GET /aws/status` - AWS credentials status
- `POST /aws/reconnect` - AWS SSO reconnection
- `POST /agent/chat` - Chat with agent
- `POST /agent/validate` - Validate contract
- `POST /projects/create` - Create project
- `GET /projects/list` - List projects
- `POST /projects/{id}/contracts/save` - Save contract
- `GET /projects/{id}/contracts/{name}/load` - Load contract

### Node.js API (Port 3000)
- `GET /health` - Health check
- `GET /api/agent/ws` - WebSocket connection
- `GET /api/templates` - List templates
- `POST /api/templates` - Create template

## Data Flow

### Contract Generation
1. User enters prompt in React UI
2. WebSocket sends to Node.js API
3. API forwards to Python Bridge
4. Agent processes with RAG context
5. Claude generates contract
6. Response sent back through API
7. React displays diff and approval UI

### Contract Validation
1. User submits contract
2. Pydantic models validate structure
3. Results returned to UI
4. Errors highlighted in editor

## Environment Configuration

```bash
# AWS
AWS_PROFILE=tribu-aws
AWS_REGION=eu-west-1

# LLM
ODCS_LLM_MODEL_ID=eu.anthropic.claude-sonnet-4-5-20250929-v1:0
ODCS_LLM_TEMPERATURE=0.1

# API
PORT=3000
PYTHON_BRIDGE_URL=http://localhost:8000
CORS_ORIGIN=http://localhost:5173
```

## Development Workflow

1. **Setup**: `.\make.ps1 setup`
2. **Install**: `.\make.ps1 install` + `.\make.ps1 web-install`
3. **AWS**: `.\make.ps1 aws-login`
4. **Run**: `.\make.ps1 web-full`
5. **Test**: `.\make.ps1 test`
6. **Format**: `.\make.ps1 format` + `.\make.ps1 web-check`

## Deployment

### Development
- All services run locally
- Python Bridge: 8000
- API: 3000
- Web: 5173

### Production
- React app: Static hosting (S3/CloudFront)
- API: Lambda/ECS
- Python Bridge: Lambda/ECS
- Database: DynamoDB/RDS
