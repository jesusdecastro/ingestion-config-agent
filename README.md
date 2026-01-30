# ODCS DataContract IDE

AI-powered IDE for creating and managing ODCS DataContracts with AWS Bedrock integration.

## 🏗️ Architecture

Modern monorepo with React frontend and Python backend:

- **Frontend**: React + TypeScript + Vite
- **API Layer**: Node.js (Fastify) + WebSocket
- **Backend**: Python FastAPI bridge → Strands Agent → AWS Bedrock
- **Ports**: Web (5173), API (3000), Python Bridge (8000)

All components use:
- Python agent implementation (`backend/`)
- AWS Bedrock Claude Sonnet 4.5
- ODCS models and validation
- RAG knowledge base

## 🚀 Quick Start

### Prerequisites

```powershell
# Install required tools
npm install -g pnpm  # For Node.js dependencies
# Install UV: https://docs.astral.sh/uv/getting-started/installation/
irm https://astral.sh/uv/install.ps1 | iex
```

### Setup

```powershell
# 1. Install Python dependencies
.\make.ps1 install

# 2. Install Node.js dependencies
.\make.ps1 web-install

# 3. Configure AWS
.\make.ps1 aws-login

# 4. Validate setup
.\make.ps1 validate
```

## 🎯 Running the Application

### Full Stack (Recommended)

```powershell
# Start all services (Python bridge + API + Web)
.\make.ps1 web-full
```

This starts:
- Python Bridge: http://localhost:8000
- API Server: http://localhost:3000
- Web App: http://localhost:5173

### Individual Services

```powershell
# Start only web frontend
.\make.ps1 web-dev

# Start only API server
.\make.ps1 api-dev

# Start only Python bridge
.\make.ps1 python-bridge
```

## 📁 Project Structure

```
odcs-ide/
├── apps/
│   ├── api/              # Node.js API server (Fastify)
│   │   ├── src/
│   │   │   ├── app.ts    # Fastify app setup
│   │   │   ├── server.ts # Server entry point
│   │   │   └── routes/   # API routes
│   │   └── python_bridge.py  # FastAPI bridge to Python agent
│   └── web/              # React frontend (Vite)
│       └── src/
│           ├── components/  # React components
│           ├── hooks/       # Custom hooks (WebSocket, etc)
│           ├── stores/      # Zustand state management
│           └── pages/       # Page components
├── backend/              # Python backend
│   ├── agent/            # Strands Agent implementation
│   ├── models/           # ODCS Pydantic models
│   ├── rag/              # RAG knowledge base
│   ├── storage/          # Storage abstraction
│   ├── templates/        # Template management
│   └── tests/            # All tests (unit, integration, property)
├── packages/shared/      # Shared TypeScript types
├── data/                 # Data files (templates, knowledge base)
├── docs/                 # Documentation
└── make.ps1              # Build commands
```

## 🔧 Development Commands

### React Web App

```powershell
.\make.ps1 web-install    # Install Node.js dependencies
.\make.ps1 web-dev        # Start React dev server
.\make.ps1 web-build      # Build for production
.\make.ps1 web-clean      # Clean build artifacts
.\make.ps1 web-full       # Start full stack
.\make.ps1 web-lint       # Check code quality with Biome
.\make.ps1 web-format     # Format code with Biome
.\make.ps1 web-check      # Check and fix code with Biome
```

### Python Backend

```powershell
.\make.ps1 install        # Install Python dependencies
.\make.ps1 test           # Run tests
.\make.ps1 test-unit      # Run unit tests only
.\make.ps1 test-coverage  # Run tests with coverage
.\make.ps1 lint           # Check code quality
.\make.ps1 format         # Format code
.\make.ps1 clean          # Clean temporary files
```

### AWS

```powershell
.\make.ps1 aws-login      # Login to AWS SSO
.\make.ps1 aws-whoami     # Show AWS identity
.\make.ps1 aws-check      # Check AWS configuration
.\make.ps1 aws-test-bedrock   # Test Bedrock access
.\make.ps1 aws-test-claude    # Test Claude access
```

## 🔌 Integration Architecture

### Application Flow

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

## 🌐 API Endpoints

### Python Bridge (Port 8000)

- `GET /health` - Health check
- `GET /aws/status` - Check AWS credentials status
- `POST /aws/reconnect` - Reconnect to AWS SSO
- `POST /agent/chat` - Send message to agent
- `POST /agent/validate` - Validate contract
- `POST /projects/create` - Create new project
- `GET /projects/list` - List all projects
- `POST /projects/{id}/contracts/save` - Save contract
- `GET /projects/{id}/contracts/{name}/load` - Load contract

### Node.js API (Port 3000)

- `GET /health` - Health check
- `GET /api/agent/ws` - WebSocket connection
- `GET /api/templates` - List templates
- `POST /api/templates` - Create template

## 🧪 Testing

```powershell
# Python tests
.\make.ps1 test           # All tests
.\make.ps1 test-unit      # Unit tests only
.\make.ps1 test-integration  # Integration tests only
.\make.ps1 test-coverage  # With coverage report

# Node.js tests
pnpm test
```

## 📦 Building for Production

```powershell
# Build React app
.\make.ps1 web-build

# Output:
# - apps/web/dist/     (Static files)
# - apps/api/dist/     (Compiled JS)
```

## 🔍 Troubleshooting

### Port Conflicts

If ports are in use:
- Web: Change `WebPort` in make.ps1
- API: Change `ApiPort` in make.ps1
- Python: Change `PythonBridgePort` in make.ps1

### AWS Issues

```powershell
# Check AWS configuration
.\make.ps1 aws-check

# Re-login
.\make.ps1 aws-login

# Test Bedrock access
.\make.ps1 aws-test-claude
```

### Dependencies

```powershell
# Clean and reinstall Python
.\make.ps1 clean
.\make.ps1 install

# Clean and reinstall Node.js
.\make.ps1 web-clean
.\make.ps1 web-install
```

## 📚 Documentation

- [Architecture](./docs/design/architecture.md)
- [RAG System](./docs/design/rag-documentation-system.md)
- [Biome Integration](./docs/development/biome-integration.md)
- [AWS Reconnection](./docs/development/aws-reconnection-feature.md)
- [Project Management](./docs/development/project-management-system.md)
- [Setup Guide](./docs/guides/setup-nodejs-windows.md)

## 🛠️ Tech Stack

### Frontend (React)
- React 18 + TypeScript
- Vite (build tool)
- TailwindCSS (styling)
- Monaco Editor (code editor)
- Zustand (state management)
- React Query (data fetching)
- **Biome** (linting + formatting, 25x faster than ESLint)

### Backend (Node.js)
- Fastify (web framework)
- WebSocket support
- TypeScript
- Zod (validation)

### Backend (Python)
- FastAPI (API framework)
- Strands Agents (AI orchestration)
- AWS Bedrock (Claude Sonnet 4.5)
- Pydantic (data validation)
- FAISS (vector search)
- Hypothesis (property-based testing)

## 🔐 Environment Variables

Create `.env` file in project root:

```bash
# AWS Configuration
AWS_PROFILE=tribu-aws
AWS_REGION=eu-west-1

# LLM Configuration
ODCS_LLM_MODEL_ID=eu.anthropic.claude-sonnet-4-5-20250929-v1:0
ODCS_LLM_TEMPERATURE=0.1
ODCS_LLM_MAX_TOKENS=4096

# API Configuration
PORT=3000
PYTHON_BRIDGE_URL=http://localhost:8000

# CORS
CORS_ORIGIN=http://localhost:5173
```

## 📝 License

Proprietary - Santander

## 🤝 Contributing

1. Follow Python PEP 8 and TypeScript standards
2. Run tests before committing: `.\make.ps1 test`
3. Format code: `.\make.ps1 format` and `.\make.ps1 web-check`
4. Update documentation
5. Use `.\make.ps1` commands for all operations

## 📞 Support

For issues or questions, contact the development team.
