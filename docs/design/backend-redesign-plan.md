# Backend Redesign Plan - RAG-Optimized ODCS Agent

**Date**: 2026-01-28  
**Objective**: Streamline backend to focus on RAG-powered ODCS guidance with 90% test coverage

## Scope

### IN SCOPE ✅
1. **RAG System** - Local FAISS-based retrieval for ODCS documentation
2. **Document Generation** - Auto-generate docs from Pydantic models
3. **Agent** - Strands-based agent with RAG integration
4. **Streamlit Interface** - IDE for ODCS editing with AI assistance

### OUT OF SCOPE ❌
1. ~~AWS Bedrock embeddings~~ **KEEP - This is the primary embedding provider** ⭐
2. S3 storage (local only for now)
3. Template storage system (simplified)
4. Version storage
5. Complex storage abstractions

### CRITICAL: AWS Bedrock Must Be Maintained ⭐
- AWS Bedrock is the PRIMARY embedding provider for production
- HuggingFace is FALLBACK only for local development
- Dual-provider architecture must be preserved
- This is the key AWS cloud integration

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     Streamlit IDE                            │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │   Editor     │  │     Chat     │  │  Validation  │      │
│  └──────────────┘  └──────────────┘  └──────────────┘      │
└─────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                    ODCS Agent (Strands)                      │
│  ┌──────────────────────────────────────────────────────┐   │
│  │  Tools: validate, search_docs, suggest_values        │   │
│  └──────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                    RAG System (FAISS)                        │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │  Doc Store   │  │  Embeddings  │  │  Retrieval   │      │
│  │   (Local)    │  │ (MiniLM-L6)  │  │  (Hybrid)    │      │
│  └──────────────┘  └──────────────┘  └──────────────┘      │
└─────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│              Document Generation (Pydantic)                  │
│  ┌──────────────────────────────────────────────────────┐   │
│  │  Auto-generate field docs, examples, validation      │   │
│  └──────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
```

## RAG System Design

### Document Structure

Each ODCS field gets a structured document:

```json
{
  "id": "metadata.id",
  "section": "metadata",
  "field": "id",
  "title": "Contract ID",
  "description": "Unique identifier for the DataContract",
  "type": "string",
  "required": true,
  "validation_rules": [
    "Must be non-empty",
    "Should use kebab-case",
    "Must be unique across organization"
  ],
  "examples": [
    "customer-data-v1",
    "sales-analytics",
    "user-behavior-tracking"
  ],
  "related_fields": ["metadata.version", "metadata.owner"],
  "common_values": [],
  "best_practices": [
    "Use descriptive names that reflect data content",
    "Include version suffix for iterative contracts",
    "Follow organization naming conventions"
  ]
}
```

### Chunking Strategy

**Approach**: Semantic chunking by field
- Each field = 1 document chunk
- Size: ~200-400 tokens per chunk
- Overlap: Cross-references to related fields
- Metadata: section, field, type, required

**Benefits**:
- Precise retrieval (field-level granularity)
- Fast queries (<200ms)
- Easy to maintain and update

### Embedding Models

**Primary (Production): AWS Bedrock Titan** ⭐
- Model: `amazon.titan-embed-text-v2:0`
- Dimensions: 1024
- Speed: 200-500ms (network + processing)
- Quality: Enterprise-grade
- **This is the required production embedding provider**

**Fallback (Local Dev): HuggingFace MiniLM**
- Model: `sentence-transformers/all-MiniLM-L6-v2`
- Dimensions: 384
- Speed: ~1000 sentences/sec on CPU
- Size: 80MB
- Quality: Good for technical docs
- **Use only for local development without AWS credentials**

### FAISS Index

**Type**: `IndexFlatL2` (exact search)
- Dataset size: <1000 documents (all ODCS fields)
- Query time: <10ms
- Memory: ~1MB
- No quantization needed for small dataset

### Retrieval Strategy

**Hybrid Search**:
1. **Vector Search** (semantic similarity)
   - Top-k: 10 candidates
   - Cosine similarity threshold: 0.7

2. **Keyword Filter** (BM25-style)
   - Exact field name matches
   - Section filters
   - Required vs optional

3. **Reranking**:
   - Boost exact field matches
   - Prioritize required fields
   - Consider user context (current section)

**Final Results**: Top 3-5 most relevant chunks

## Document Generation

### Auto-Generation from Pydantic

```python
def generate_field_documentation(model: Type[BaseModel]) -> list[Document]:
    """Generate structured docs from Pydantic model."""
    docs = []
    
    for field_name, field_info in model.model_fields.items():
        doc = {
            "id": f"{model.__name__}.{field_name}",
            "field": field_name,
            "description": field_info.description or "",
            "type": str(field_info.annotation),
            "required": field_info.is_required(),
            "default": field_info.default if field_info.default else None,
            "validation_rules": extract_validators(field_info),
            "examples": generate_examples(field_info),
        }
        docs.append(doc)
    
    return docs
```

### Documentation Categories

1. **Field Documentation** - Per-field details
2. **Section Documentation** - Section-level guidance
3. **Validation Rules** - What makes a valid contract
4. **Examples** - Real-world ODCS examples
5. **Best Practices** - Industry-specific guidance

## Agent Design

### Core Tools

```python
@tool
def search_documentation(query: str, section: str = None) -> list[dict]:
    """Search ODCS documentation using RAG."""
    # Hybrid search with reranking
    results = rag_system.search(query, section=section, top_k=5)
    return [
        {
            "field": r.metadata["field"],
            "description": r.content,
            "examples": r.metadata.get("examples", []),
        }
        for r in results
    ]

@tool
def validate_contract(contract: dict) -> dict:
    """Validate ODCS contract structure."""
    # Use Pydantic validators
    validator = DataContractValidator(**contract)
    result = validator.validate_full()
    return {
        "is_valid": result.is_valid,
        "errors": result.errors,
        "warnings": result.warnings,
    }

@tool
def suggest_field_values(section: str, field: str) -> list[str]:
    """Suggest values for a field based on context."""
    # Query RAG for common values
    docs = rag_system.search(f"{section}.{field} common values", top_k=1)
    return docs[0].metadata.get("common_values", [])
```

### Agent Prompt

Focus on:
- Guiding users through ODCS creation
- Explaining field requirements
- Providing relevant examples
- Validating as they build

## Implementation Plan

### Phase 1: Optimize RAG System (Day 1)
- [ ] ~~Remove AWS Bedrock embeddings~~ **KEEP - Required for production** ⭐
- [ ] Implement field-level document chunking
- [ ] Generate docs from Pydantic models
- [ ] Optimize FAISS index configuration
- [ ] Add query result caching
- [ ] Keep dual-provider support (Bedrock primary, HuggingFace fallback)

### Phase 2: Optimize RAG (Day 1-2)
- [ ] Implement semantic chunking by field
- [ ] Generate docs from Pydantic models
- [ ] Build FAISS index with IndexFlatL2
- [ ] Implement hybrid search with reranking
- [ ] Add caching for common queries

### Phase 3: Test Coverage (Day 2-3)
- [ ] Unit tests for RAG components (90%+)
- [ ] Unit tests for document generation (90%+)
- [ ] Unit tests for agent tools (90%+)
- [ ] Integration tests for RAG retrieval quality
- [ ] Integration tests for agent-RAG-UI flow

### Phase 4: Performance Validation (Day 3)
- [ ] Measure retrieval latency (<200ms)
- [ ] Measure end-to-end query time (<500ms)
- [ ] Test retrieval accuracy (precision@5 >80%)
- [ ] Validate with real user queries

## Success Metrics

### Performance
- RAG query latency: <200ms (p95)
- End-to-end response: <500ms (p95)
- Memory usage: <500MB
- Startup time: <5s

### Quality
- Retrieval precision@5: >80%
- Retrieval recall@5: >70%
- User satisfaction: >4/5
- Test coverage: >90%

### Maintainability
- Lines of code: <5000 (backend)
- Cyclomatic complexity: <10 per function
- Documentation coverage: 100%
- Type hint coverage: 100%

## Files to Keep (DO NOT REMOVE) ⭐

```
src/odcs_agent/rag/bedrock_embeddings.py  # ⭐ REQUIRED - Primary embedding provider
src/odcs_agent/rag/semantic_search.py     # Keep dual-provider support
src/odcs_agent/rag/rag_system.py          # Keep Bedrock configuration
```

## Files to Simplify (Optional)

```
src/odcs_agent/storage/sample_data.py     # Could simplify
src/odcs_agent/storage/cli.py             # Could simplify
src/odcs_agent/storage/initialization.py  # Could simplify
src/odcs_agent/storage/version_storage.py # Could remove if not used
src/odcs_agent/templates/manager.py       # Could simplify
src/odcs_agent/templates/generator.py     # Could simplify
```

## Files to Keep & Optimize

```
src/odcs_agent/models/                    # Core Pydantic models
src/odcs_agent/agent/odcs_agent.py        # Strands agent
src/odcs_agent/agent/tools.py             # Agent tools
src/odcs_agent/rag/semantic_search.py     # Local embeddings
src/odcs_agent/rag/faiss_store.py         # FAISS index
src/odcs_agent/rag/knowledge_base.py      # Document store
src/odcs_agent/rag/rag_system.py          # RAG orchestration
src/odcs_agent/interface/                 # Streamlit UI
```

## Next Steps

1. Create backup branch
2. Remove out-of-scope components
3. Implement optimized RAG system
4. Generate documentation from Pydantic
5. Write comprehensive tests
6. Validate performance and quality
