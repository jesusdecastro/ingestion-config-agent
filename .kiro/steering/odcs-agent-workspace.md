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
