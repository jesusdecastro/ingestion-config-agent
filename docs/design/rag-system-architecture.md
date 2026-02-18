# RAG System Architecture - ODCS Agent

## Overview

The ODCS Agent uses a Retrieval-Augmented Generation (RAG) system to provide accurate, contextual responses based on ODCS documentation, examples, and best practices.

## Architecture Components

```
┌─────────────────────────────────────────────────────────────┐
│                      ODCS Agent                              │
│  ┌────────────────────────────────────────────────────────┐ │
│  │              RAG System Orchestrator                    │ │
│  │  - Query processing                                     │ │
│  │  - Context management                                   │ │
│  │  - Response generation                                  │ │
│  └────────────────────────────────────────────────────────┘ │
│           │                    │                    │         │
│           ▼                    ▼                    ▼         │
│  ┌──────────────┐   ┌──────────────┐   ┌──────────────┐    │
│  │  Knowledge   │   │   Semantic   │   │    FAISS     │    │
│  │     Base     │   │    Search    │   │ Vector Store │    │
│  └──────────────┘   └──────────────┘   └──────────────┘    │
│           │                    │                    │         │
│           ▼                    ▼                    ▼         │
│  ┌──────────────────────────────────────────────────────┐   │
│  │              Document Storage                         │   │
│  │  - Markdown files                                     │   │
│  │  - JSON metadata                                      │   │
│  │  - Vector embeddings                                  │   │
│  └──────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
```

## Core Components

### 1. RAG System (`backend/rag/rag_system.py`)

**Purpose**: Main orchestrator for knowledge retrieval and response generation.

**Key Features**:
- Query processing with context
- Multi-source document retrieval
- Confidence scoring
- Source document tracking
- Related topic extraction

**Main Methods**:
- `query_knowledge_base()`: Process user queries with contextual filtering
- `get_contextual_examples()`: Retrieve section-specific examples
- `get_validation_help()`: Provide validation error assistance
- `add_document_to_knowledge_base()`: Add new documents with embeddings

### 2. Semantic Search Engine (`backend/rag/semantic_search.py`)

**Purpose**: Vector-based semantic search with embedding generation.

**Embedding Providers**:
- **Bedrock** (Production): AWS Titan Embed Text v2 (1024 dimensions)
- **HuggingFace** (Development): all-MiniLM-L6-v2 (384 dimensions)

**Key Features**:
- Query preprocessing and enhancement
- Contextual filtering (document type, industry, complexity)
- Similarity calculation (cosine similarity)
- Contextual ranking with boost factors

**Boost Factors**:
- Experience level match: 1.1-1.2x
- High quality documents (>80): 1.15x
- Recent access: 1.05x

### 3. FAISS Vector Store (`backend/rag/faiss_store.py`)

**Purpose**: Efficient vector similarity search with disk persistence.

**Features**:
- Fast nearest neighbor search
- Persistent storage (survives restarts)
- Normalized vectors for cosine similarity
- Metadata tracking (document IDs)

**Performance**:
- O(n) search complexity (flat index)
- Suitable for <100K documents
- Can be upgraded to IVF index for larger datasets

### 4. Knowledge Base (`backend/rag/knowledge_base.py`)

**Purpose**: Document storage and management.

**Document Types**:
- `DOCUMENTATION`: ODCS specification, guides
- `EXAMPLE`: Complete contract examples
- `BEST_PRACTICE`: Validation rules, patterns
- `TUTORIAL`: Step-by-step guides
- `SCHEMA`: Field definitions, structures

**Metadata Tracked**:
- Title, description, tags
- Category path (hierarchical)
- Quality score (0-100)
- Complexity level (beginner/intermediate/advanced)
- Industry (finance, healthcare, retail, etc.)
- Last accessed timestamp
- Source file path

## Document Ingestion Flow

```
1. Markdown File
   ↓
2. Parse Frontmatter (metadata)
   ↓
3. Extract Content Sections
   ↓
4. Generate Embedding (Bedrock/HuggingFace)
   ↓
5. Store in Knowledge Base
   ↓
6. Add to FAISS Index
   ↓
7. Save Metadata to JSON
```

## Query Processing Flow

```
1. User Query
   ↓
2. Preprocess Query
   - Lowercase
   - Remove stop words
   - Add context (current section, etc.)
   ↓
3. Generate Query Embedding
   ↓
4. Search FAISS Index (if available)
   OR
   Search All Documents (fallback)
   ↓
5. Apply Contextual Filters
   - Document type
   - Industry
   - Complexity level
   - Current section
   ↓
6. Calculate Similarity Scores
   ↓
7. Apply Ranking Boosts
   - Quality score
   - Experience level match
   - Recency
   ↓
8. Generate Response
   - Synthesize answer
   - Extract source metadata
   - Calculate confidence
   ↓
9. Return RAGResponse
   - answer: Synthesized text
   - sources: Source documents
   - source_documents: Metadata for viewer
   - confidence: 0.0-1.0
   - related_topics: Tags/keywords
```

## Confidence Scoring

Confidence is calculated using weighted average of relevance scores:

```python
confidence = weighted_sum / total_weight
where:
  weight(i) = 1.0 / (i + 1)  # Higher weight for top results
  
# Quality boost
if avg_quality > 80:
    confidence += 0.1
elif avg_quality > 60:
    confidence += 0.05
```

**Confidence Levels**:
- **High** (≥0.8): Very relevant, high-quality sources
- **Medium** (0.6-0.8): Relevant sources, good quality
- **Low** (<0.6): Potentially relevant, lower confidence

## Document Storage Structure

```
data/knowledge_base/
├── documentation/
│   ├── ingestion_complete_guide.md
│   ├── metadata_section_guide.md
│   └── scheduling_section_guide.md
├── examples/
│   └── complete_contracts.md
├── best_practices/
│   └── validation_and_errors.md
├── generated/
│   ├── field_documentation.json
│   └── searchable_documents.json
├── faiss_index/
│   ├── faiss.index
│   └── metadata.pkl
├── documents.json
└── index.json
```

## Embedding Generation

### Bedrock (Production)

```python
model: amazon.titan-embed-text-v2:0
dimensions: 1024
normalization: True
region: eu-west-1

# Text preparation
text = f"{title}\n{content}"
if len(text) > 2000:
    text = text[:2000] + "..."

# Generate embedding
embedding = bedrock_client.invoke_model(
    modelId=model_id,
    body=json.dumps({"inputText": text})
)
```

### HuggingFace (Development)

```python
model: all-MiniLM-L6-v2
dimensions: 384
cache_dir: data/models/

# Generate embedding
embedding = model.encode(text, convert_to_numpy=True)

# Normalize
norm = np.linalg.norm(embedding)
embedding = embedding / norm
```

## Contextual Filtering

The RAG system applies multiple filters based on context:

### 1. Document Type Filter
```python
if context.get("document_type") == "example":
    # Only return example documents
    filtered = [doc for doc in docs if doc.document_type == DocumentType.EXAMPLE]
```

### 2. Industry Filter
```python
if context.get("industry") == "finance":
    # Only return finance-specific documents
    filtered = [doc for doc in docs if doc.metadata.industry == "finance"]
```

### 3. Complexity Filter
```python
if context.get("experience_level") == "beginner":
    # Prefer beginner-level documents
    filtered = [doc for doc in docs if doc.metadata.complexity_level == "beginner"]
```

### 4. Section Filter
```python
if context.get("current_section") == "ingestion":
    # Only return documents relevant to ingestion section
    filtered = [doc for doc in docs if "ingestion" in doc.content.lower()]
```

## Response Generation

The RAG system synthesizes answers from multiple sources:

```python
def _synthesize_answer(query, search_results, context):
    # 1. Use top result as primary source
    top_result = search_results[0]
    answer = f"Based on the documentation, {extract_key_info(top_result)}"
    
    # 2. Add supporting information from other results
    for result in search_results[1:3]:
        answer += f" Additionally, {extract_key_info(result)}"
    
    # 3. Add context-specific guidance
    if context.get("current_section"):
        answer += f" For the {section} section, refer to the provided examples."
    
    return answer
```

## Source Document Metadata

Each response includes detailed source metadata for the document viewer:

```python
source_documents = [
    {
        "id": "doc_123",
        "title": "Ingestion Complete Guide",
        "type": "documentation",
        "category": "documentation/ingestion",
        "file_path": "data/knowledge_base/documentation/ingestion_complete_guide.md",
        "content": "# Full markdown content...",
        "tags": ["ingestion", "databricks", "aws"],
        "quality_score": 95
    }
]
```

## Performance Optimization

### FAISS Index
- **Enabled by default** for faster search
- **Fallback** to in-memory search if FAISS fails
- **Persistence** across restarts

### Embedding Caching
- Documents store embeddings after first generation
- No re-computation on subsequent queries
- Reduces Bedrock API calls

### Query Debouncing
- Frontend debounces queries (1 second)
- Reduces unnecessary backend calls
- Improves user experience

## Guardrails

The system includes strict guardrails to keep responses focused:

### Topic Boundaries
- ✅ ODCS DataContract creation and validation
- ✅ ODCS specification questions
- ✅ Databricks/AWS ingestion configuration
- ✅ ODCS best practices and examples
- ❌ General programming advice
- ❌ Other data formats (Avro, Protobuf)
- ❌ Infrastructure advice beyond ODCS
- ❌ Casual conversation

### Response Redirection
If user asks off-topic questions:
```
"I'm specialized in ODCS DataContracts. I can help you with contract creation, 
validation, and ODCS-specific questions. How can I assist with your DataContract?"
```

## Future Enhancements

### Short Term
1. **Hybrid Search**: Combine semantic + keyword search
2. **Query Expansion**: Use synonyms and related terms
3. **Answer Highlighting**: Show relevant sections in sources
4. **Feedback Loop**: Learn from user interactions

### Long Term
1. **IVF Index**: Scale to 100K+ documents
2. **Multi-modal**: Support images, diagrams
3. **Fine-tuned Embeddings**: ODCS-specific embeddings
4. **Active Learning**: Improve based on user feedback

## Monitoring and Metrics

### Key Metrics
- **Query Latency**: Time to generate response
- **Confidence Distribution**: High/Medium/Low ratio
- **Source Quality**: Average quality score of retrieved documents
- **Cache Hit Rate**: Percentage of cached embeddings used
- **FAISS Performance**: Search time vs in-memory search

### Logging
```python
logger.info("Processing RAG query: %s", query)
logger.info("Found %d similar documents in %.3fs", len(results), elapsed_time)
logger.info("Generated RAG response with %d sources, confidence: %.2f", 
            len(sources), confidence)
```

## Testing Strategy

### Unit Tests
- Embedding generation
- Similarity calculation
- Contextual filtering
- Response synthesis

### Integration Tests
- End-to-end query processing
- FAISS index operations
- Document ingestion flow

### Property-Based Tests
- Query preprocessing invariants
- Confidence score bounds
- Similarity score properties

## References

- [FAISS Documentation](https://github.com/facebookresearch/faiss)
- [Sentence Transformers](https://www.sbert.net/)
- [AWS Bedrock Embeddings](https://docs.aws.amazon.com/bedrock/latest/userguide/embeddings.html)
- [RAG Best Practices](https://www.pinecone.io/learn/retrieval-augmented-generation/)
