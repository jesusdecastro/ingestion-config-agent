---
inclusion: always
---

# ODCS Agent Workspace

**Stack**: Python 3.11+ | React + TypeScript | AWS Bedrock | Strands Agents  
**Focus**: AI-powered ODCS DataContract generation and validation

## Core Paths

### Implementation
- **Backend**: `backend/` (models, agent, rag, storage, tests)
- **Frontend**: `apps/web/` (React TypeScript application)
- **API**: `apps/api/` (Node.js API server)
- **Bridge**: `apps/api/python_bridge.py` (FastAPI Python bridge)

### Documentation  
- **Design**: `docs/design/` - Architecture, RAG system, deployment
- **Guides**: `docs/guides/` - User documentation, tutorials
- **Knowledge**: `data/knowledge_base/` - ODCS schemas, examples, best practices

### Infrastructure
- **Terraform**: `infrastructure/modules/odcs-agent/`
- **Environments**: `infrastructure/environments/{dev,staging,prod}/`

## Component Structure
```
backend/
├── models/     # Pydantic ODCS models and validators
├── agent/      # Strands Agent implementation with tools  
├── rag/        # RAG system for ODCS knowledge retrieval
├── storage/    # Storage abstraction (local/S3)
├── templates/  # ODCS template management
└── tests/      # All tests (unit, integration, property)

apps/
├── web/        # React TypeScript frontend
└── api/        # Node.js API server + Python bridge
```

## Build System

### Using make.ps1

**CRITICAL**: Always use `make.ps1` for repository operations instead of direct commands.

```powershell
# ✅ CORRECT - Use make.ps1
.\make.ps1 test
.\make.ps1 format
.\make.ps1 web-full

# ❌ WRONG - Don't use direct commands
pytest
black backend/
pnpm dev
```

### Available Commands

```powershell
# Setup and installation
.\make.ps1 setup          # Complete environment setup
.\make.ps1 install        # Install Python dependencies
.\make.ps1 web-install    # Install Node.js dependencies

# Running
.\make.ps1 web-full       # Start full stack (Python + API + Web)
.\make.ps1 web-dev        # Start React web app only
.\make.ps1 api-dev        # Start Node.js API only
.\make.ps1 python-bridge  # Start Python bridge only

# Testing
.\make.ps1 test           # Run all Python tests
.\make.ps1 test-unit      # Unit tests only
.\make.ps1 test-coverage  # With coverage report

# Code quality
.\make.ps1 format         # Format Python code
.\make.ps1 lint           # Check Python quality
.\make.ps1 web-check      # Check and fix frontend code
.\make.ps1 clean          # Clean temp files

# AWS
.\make.ps1 aws-check      # Check AWS setup
.\make.ps1 aws-login      # Login to AWS SSO
.\make.ps1 validate       # Complete validation
```

### Adding New Commands

If you find yourself running the same command sequence repeatedly:

1. **Add it to make.ps1** instead of documenting the manual steps
2. **Use descriptive names** that match the action (e.g., `deploy-dev`, `backup-data`)
3. **Follow existing patterns** in make.ps1 for consistency
4. **Document in help** by adding to the `Show-Help` function

Example:
```powershell
# If you frequently need to regenerate RAG knowledge:
# ✅ Add to make.ps1
function Update-RagKnowledge {
    Write-Header "Updating RAG Knowledge Base"
    & $Global:Config.UvCmd run python backend/scripts/generate_rag_knowledge.py
}

# Then use:
.\make.ps1 update-rag

# ❌ Don't document manual steps
# "Run: uv run python backend/scripts/generate_rag_knowledge.py"
```

### Why Use make.ps1?

- **Consistency**: Same commands work for everyone
- **Environment**: Handles UV, venv, AWS config automatically
- **Error handling**: Validates prerequisites before running
- **Documentation**: Self-documenting with `.\make.ps1 help`
- **Maintenance**: Update once, works everywhere
