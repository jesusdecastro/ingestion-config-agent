---
inclusion: always
---

# ODCS Agent Workspace

**Stack**: Python 3.11+ | Streamlit | AWS Bedrock | Strands Agents  
**Focus**: AI-powered ODCS DataContract generation and validation

## Core Paths

### Implementation
- **Source**: `src/odcs_agent/` (models, agent, interface, rag, storage)
- **Tests**: `tests/` (unit, property, integration)

### Documentation  
- **Design**: `docs/design/` - Architecture, RAG system, deployment
- **Guides**: `docs/guides/` - User documentation, tutorials
- **Knowledge**: `data/knowledge_base/` - ODCS schemas, examples, best practices

### Infrastructure
- **Terraform**: `infrastructure/modules/odcs-agent/`
- **Environments**: `infrastructure/environments/{dev,staging,prod}/`

## Component Structure
```
models/     # Pydantic ODCS models and validators
agent/      # Strands Agent implementation with tools  
interface/  # Streamlit web interface components
rag/        # RAG system for ODCS knowledge retrieval
storage/    # Storage abstraction (local/S3)
templates/  # ODCS template management
```

## Build System

### Using make.ps1

**CRITICAL**: Always use `make.ps1` for repository operations instead of direct commands.

```powershell
# ✅ CORRECT - Use make.ps1
.\make.ps1 test
.\make.ps1 format
.\make.ps1 run-ide

# ❌ WRONG - Don't use direct commands
pytest
black src/
streamlit run run_ide.py
```

### Available Commands

```powershell
# Setup and installation
.\make.ps1 setup          # Complete environment setup
.\make.ps1 install        # Install dependencies
.\make.ps1 sync           # Sync with uv.lock

# Running
.\make.ps1 run-ide        # Start IDE interface
.\make.ps1 run-debug      # Start with debug logging

# Testing
.\make.ps1 test           # Run all tests
.\make.ps1 test-unit      # Unit tests only
.\make.ps1 test-coverage  # With coverage report

# Code quality
.\make.ps1 format         # Format code
.\make.ps1 lint           # Check quality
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
    & $Global:Config.UvCmd run python scripts/generate_rag_knowledge.py
}

# Then use:
.\make.ps1 update-rag

# ❌ Don't document manual steps
# "Run: uv run python scripts/generate_rag_knowledge.py"
```

### Why Use make.ps1?

- **Consistency**: Same commands work for everyone
- **Environment**: Handles UV, venv, AWS config automatically
- **Error handling**: Validates prerequisites before running
- **Documentation**: Self-documenting with `.\make.ps1 help`
- **Maintenance**: Update once, works everywhere
