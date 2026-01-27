---
inclusion: manual
---

# Steering Guide

**Optimized for ODCS Agent with Context Engineering - 2025**

## Always Active (High-Signal Context)

- **core-principles.md** - Code quality, testing, security
- **docstring-enforcement.md** - Concise Sphinx format
- **docs-organization.md** - All docs in `docs/` (never root)
- **odcs-agent-workspace.md** - Workspace context
- **agent-architecture.md** - ODCS Agent architecture
- **spec-workflow.md** - Spec development and status tracking

## Context-Engineered Activation

### Auto-Activated by File Path (Retrieval Pattern)
- `tests/` → **testing-essentials.md**
- `interface/` → **streamlit-interface-patterns.md**
- `docs/` → **documentation-guide.md**

### On-Demand Activation (Offloading Pattern)
- `#rag-knowledge-system` - RAG and knowledge base patterns
- `#bedrock-strands-integration` - AWS Bedrock and Strands Agents
- `#aws-terraform-setup` - AWS authentication and Terraform

## Context Engineering Benefits

- **Token Optimized**: 60% reduction in context size vs. previous version
- **High-Signal**: Only essential patterns for ODCS Agent development
- **Dynamic Loading**: Context loaded based on file patterns and explicit requests
- **Isolation**: Specialized documents prevent context poisoning
- **Actionable**: Copy-paste examples for Bedrock, Strands, Streamlit
