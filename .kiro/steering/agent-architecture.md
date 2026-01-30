---
inclusion: always
keywords: ["agent", "odcs", "bedrock", "strands"]
---

# ODCS Agent Architecture

## Layout
```
backend/
├── models/      # Pydantic ODCS models and validators
├── agent/       # Strands Agent implementation  
├── rag/         # RAG system for knowledge retrieval
├── storage/     # Storage abstraction (local/S3)
├── templates/   # ODCS template management
├── tests/       # All tests (unit, integration, property)
└── config.py    # Configuration management
```

## Key Rules
- **Agent**: Strands framework, delegates to specialized tools
- **RAG**: Vector search over ODCS knowledge base
- **Storage**: Abstracted (local files for dev, S3 for prod)
- **Naming**: `snake_case`, `PascalCase` classes, `UPPER_CASE` constants

## Responsibilities
- **Models**: ODCS schema validation, Pydantic models
- **Agent**: LLM orchestration, tool coordination, context management
- **RAG**: Document retrieval, semantic search, context injection
- **Storage**: Template persistence, configuration management
- **Templates**: ODCS examples, scaffolding, best practices
