# RAG Retrieval Strategy

## Overview

The ODCS Agent uses a sophisticated retrieval strategy to find the most relevant documentation for user queries. This document explains the retrieval process, ranking algorithms, and optimization techniques.

## Retrieval Pipeline

```
User Query
    ↓
1. Query Preprocessing
    ↓
2. Context Enhancement
    ↓
3. Embedding Generation
    ↓
4. Vector Search (FAISS)
    ↓
5. Contextual Filtering
    ↓
6. Similarity Scoring
    ↓
7. Ranking & Boosting
    ↓
8. Result Selection
    ↓
Retrieved Documents
```

## 1. Query Preprocessing

### Normalization

```python
def preprocess_query(query: str) -> str:
    # 1. Lowercase
    query = query.lower()
    
    # 2. Remove extra whitespace
    query = " ".join(query.split())
    
    # 3. Remove stop words (optional)
    # Kept for semantic meaning in embeddings
    
    return query
```

### Stop Words

Common words with low semantic value:
```python
STOP_WORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by",
    "for", "from", "has", "he", "in", "is", "it", "its",
    "of", "on", "that", "the", "to", "was", "will", "with"
}
```

**Note**: Stop words are NOT removed for embedding generation as they provide context.

## 2. Context Enhancement

### Current Section Context

If user is working on a specific section, enhance query:

```python
if context.get("current_section") == "ingestion":
    enhanced_query = f"ingestion {original_query}"
```

**Example**:
- Original: "how to configure databricks"
- Enhanced: "ingestion how to configure databricks"

### Experience Level Context

Adjust query based on user experience:

```python
if context.get("experience_level") == "beginner":
    # Prefer simpler, introductory documents
    filters["complexity_level"] = "beginner"
```

### Industry Context

Filter by industry if specified:

```python
if context.get("industry") == "finance":
    # Only return finance-specific documents
    filters["industry"] = "finance"
```

## 3. Embedding Generation

### Bedrock Embeddings (Production)

```python
model: amazon.titan-embed-text-v2:0
dimensions: 1024
normalization: True

# Generate embedding
response = bedrock_client.invoke_model(
    modelId="amazon.titan-embed-text-v2:0",
    body=json.dumps({
        "inputText": query,
        "dimensions": 1024,
        "normalize": True
    })
)

embedding = json.loads(response['body'].read())['embedding']
```

**Advantages**:
- High-quality embeddings
- Optimized for semantic search
- Consistent with document embeddings
- No local model loading

### HuggingFace Embeddings (Development)

```python
model: all-MiniLM-L6-v2
dimensions: 384
cache_dir: data/models/

# Generate embedding
embedding = model.encode(query, convert_to_numpy=True)

# Normalize
norm = np.linalg.norm(embedding)
embedding = embedding / norm
```

**Advantages**:
- Fast local inference
- No API costs
- Offline capability
- Good for development

## 4. Vector Search

### FAISS Index Search

```python
# Normalize query vector
query_vector = query_embedding / np.linalg.norm(query_embedding)

# Search index
k = max_results * 2  # Get more for filtering
scores, indices = faiss_index.search(query_vector, k)

# Convert inner product to similarity [0, 1]
similarities = (scores + 1.0) / 2.0
```

**Index Type**: `IndexFlatIP` (Inner Product)
- Exact search (no approximation)
- Suitable for <100K documents
- O(n) complexity

**Future**: Upgrade to `IndexIVFFlat` for >100K documents

### Fallback: In-Memory Search

If FAISS fails or unavailable:

```python
for document in documents:
    similarity = cosine_similarity(query_embedding, document.embedding)
    if similarity >= min_threshold:
        results.append((document, similarity))

results.sort(key=lambda x: x[1], reverse=True)
```

## 5. Contextual Filtering

### Document Type Filter

```python
if context.get("document_type") == "example":
    filtered = [doc for doc in docs 
                if doc.document_type == DocumentType.EXAMPLE]
```

**Use Cases**:
- User asks for examples: filter to `example` type
- User asks for documentation: filter to `documentation` type
- User asks for best practices: filter to `best_practice` type

### Industry Filter

```python
if context.get("industry"):
    filtered = [doc for doc in docs 
                if doc.metadata.industry == context["industry"]
                or doc.metadata.industry == "general"]
```

**Logic**: Include industry-specific AND general documents

### Complexity Filter

```python
if context.get("experience_level") == "beginner":
    # Prefer beginner and intermediate docs
    filtered = [doc for doc in docs 
                if doc.metadata.complexity_level in ["beginner", "intermediate"]]
```

**Levels**:
- Beginner: Only beginner docs
- Intermediate: Beginner + intermediate docs
- Advanced: All docs

### Section Filter

```python
if context.get("current_section"):
    section = context["current_section"].lower()
    filtered = [doc for doc in docs 
                if section in doc.content.lower()
                or section in doc.metadata.title.lower()
                or any(section in tag.lower() for tag in doc.metadata.tags)]
```

**Matching**:
- Content contains section name
- Title contains section name
- Tags contain section name

## 6. Similarity Scoring

### Cosine Similarity

```python
def cosine_similarity(vec1, vec2):
    dot_product = np.dot(vec1, vec2)
    norm1 = np.linalg.norm(vec1)
    norm2 = np.linalg.norm(vec2)
    
    if norm1 == 0 or norm2 == 0:
        return 0.0
    
    similarity = dot_product / (norm1 * norm2)
    
    # Normalize to [0, 1]
    similarity = (similarity + 1.0) / 2.0
    
    return similarity
```

**Range**: 0.0 (completely different) to 1.0 (identical)

### Confidence Levels

```python
if similarity >= 0.8:
    confidence = "high"
elif similarity >= 0.6:
    confidence = "medium"
else:
    confidence = "low"
```

**Thresholds**:
- **High** (≥0.8): Very relevant, high confidence
- **Medium** (0.6-0.8): Relevant, moderate confidence
- **Low** (<0.6): Potentially relevant, low confidence

## 7. Ranking & Boosting

### Base Ranking

Documents sorted by similarity score (descending).

### Quality Boost

```python
if document.metadata.quality_score > 80:
    boost_factor *= 1.15  # +15% boost
elif document.metadata.quality_score > 60:
    boost_factor *= 1.05  # +5% boost
```

**Rationale**: High-quality documents are more reliable

### Experience Level Boost

```python
if user_level == "beginner" and doc_level == "beginner":
    boost_factor *= 1.2  # +20% boost
elif user_level == "intermediate" and doc_level in ["beginner", "intermediate"]:
    boost_factor *= 1.1  # +10% boost
elif user_level == "advanced" and doc_level == "advanced":
    boost_factor *= 1.1  # +10% boost
```

**Rationale**: Match document complexity to user experience

### Recency Boost

```python
if document.last_accessed:
    # Recently accessed documents get small boost
    boost_factor *= 1.05  # +5% boost
```

**Rationale**: Recently accessed documents may be more relevant to current work

### Combined Boost

```python
new_score = min(1.0, original_score * boost_factor)
```

**Cap**: Maximum score is 1.0

## 8. Result Selection

### Top-K Selection

```python
# Select top K results after ranking
results = sorted_results[:max_results]
```

**Default**: `max_results = 5`

### Minimum Threshold

```python
# Filter out low-confidence results
results = [r for r in results if r.relevance_score >= min_confidence]
```

**Default**: `min_confidence = 0.3`

### Diversity

Ensure diverse document types:

```python
# Prefer mix of documentation, examples, best practices
selected = []
types_seen = set()

for result in results:
    doc_type = result.document.document_type
    if doc_type not in types_seen or len(selected) < 3:
        selected.append(result)
        types_seen.add(doc_type)
```

**Goal**: Provide varied perspectives

## Retrieval Scenarios

### Scenario 1: General Question

**Query**: "How do I configure ingestion?"

**Process**:
1. Preprocess: "how do i configure ingestion"
2. No specific context
3. Generate embedding
4. Search all documents
5. Filter: No filters applied
6. Rank by similarity
7. Return top 5 results

**Expected Results**:
- Ingestion Complete Guide (documentation)
- Complete Contracts (examples)
- Validation Best Practices (best_practice)

### Scenario 2: Section-Specific Question

**Query**: "What fields are required in metadata?"

**Context**: `{"current_section": "metadata"}`

**Process**:
1. Preprocess: "what fields are required in metadata"
2. Enhance: "metadata what fields are required in metadata"
3. Generate embedding
4. Search all documents
5. Filter: Section = "metadata"
6. Rank by similarity + section relevance
7. Return top 5 results

**Expected Results**:
- Metadata Section Guide (documentation)
- Complete Contracts with metadata examples
- Field Documentation (generated)

### Scenario 3: Industry-Specific Question

**Query**: "Show me a finance contract example"

**Context**: `{"industry": "finance", "document_type": "example"}`

**Process**:
1. Preprocess: "show me a finance contract example"
2. Generate embedding
3. Search all documents
4. Filter: Industry = "finance", Type = "example"
5. Rank by similarity
6. Return top 5 results

**Expected Results**:
- Finance examples from Complete Contracts
- Finance-specific templates
- Finance best practices

### Scenario 4: Validation Error Help

**Query**: "Fix error: metadata.owner is required"

**Context**: `{"document_type": "best_practice", "current_section": "validation"}`

**Process**:
1. Preprocess: "fix error metadata owner is required"
2. Enhance: "validation fix error metadata owner is required"
3. Generate embedding
4. Search all documents
5. Filter: Type = "best_practice", Section = "validation"
6. Rank by similarity
7. Return top 3 results (fewer for specific errors)

**Expected Results**:
- Validation and Errors guide
- Metadata Section Guide
- Field Documentation for owner field

## Performance Optimization

### Caching

**Document Embeddings**: Cached after first generation
- Stored in document object
- Persisted to disk
- No re-computation needed

**FAISS Index**: Loaded once at startup
- Kept in memory
- Fast search (milliseconds)
- Periodic refresh for new documents

### Batch Processing

**Multiple Queries**: Process in batch
```python
embeddings = model.encode(queries, batch_size=32)
```

**Benefits**:
- Faster than sequential
- Better GPU utilization
- Reduced API calls

### Lazy Loading

**Models**: Load only when needed
```python
@property
def model(self):
    if self._model is None:
        self._model = load_model()
    return self._model
```

**Benefits**:
- Faster startup
- Lower memory usage
- On-demand initialization

## Monitoring and Metrics

### Query Metrics

```python
{
    "query": "how to configure ingestion",
    "preprocessing_time_ms": 2,
    "embedding_time_ms": 45,
    "search_time_ms": 8,
    "filtering_time_ms": 3,
    "ranking_time_ms": 5,
    "total_time_ms": 63,
    "results_count": 5,
    "avg_confidence": 0.82
}
```

### Retrieval Quality

```python
{
    "high_confidence_rate": 0.65,  # % of results with confidence >= 0.8
    "medium_confidence_rate": 0.30,
    "low_confidence_rate": 0.05,
    "avg_quality_score": 88,
    "diversity_score": 0.8  # Mix of document types
}
```

### System Health

```python
{
    "faiss_index_size": 1247,
    "documents_with_embeddings": 1247,
    "cache_hit_rate": 0.95,
    "avg_search_latency_ms": 8,
    "p95_search_latency_ms": 15,
    "p99_search_latency_ms": 25
}
```

## Troubleshooting

### Low Relevance Scores

**Problem**: All results have low confidence (<0.6)

**Causes**:
- Query too vague
- Missing relevant documents
- Poor query embedding

**Solutions**:
- Ask user to clarify query
- Add more documents to knowledge base
- Enhance query with context

### No Results Found

**Problem**: No documents match filters

**Causes**:
- Filters too restrictive
- Missing documents for topic
- Incorrect context

**Solutions**:
- Relax filters (remove industry filter)
- Add general documents
- Verify context is correct

### Slow Search

**Problem**: Search takes >100ms

**Causes**:
- Large document set (>10K)
- FAISS not enabled
- Slow embedding generation

**Solutions**:
- Enable FAISS index
- Upgrade to IVF index
- Use Bedrock embeddings (faster)

## Future Enhancements

### Hybrid Search

Combine semantic + keyword search:

```python
semantic_score = cosine_similarity(query_emb, doc_emb)
keyword_score = bm25_score(query, document)

final_score = 0.7 * semantic_score + 0.3 * keyword_score
```

**Benefits**:
- Better for exact matches
- Handles technical terms
- More robust

### Query Expansion

Expand query with synonyms:

```python
query = "configure ingestion"
expanded = "configure setup ingestion data loading"
```

**Benefits**:
- Better recall
- Handles terminology variations
- More comprehensive results

### Re-ranking

Use cross-encoder for final ranking:

```python
# Initial retrieval (fast)
candidates = vector_search(query, k=100)

# Re-rank top candidates (slow but accurate)
reranked = cross_encoder.rank(query, candidates[:20])
```

**Benefits**:
- Higher precision
- Better relevance
- More accurate

### Feedback Loop

Learn from user interactions:

```python
if user_clicked_result:
    # Boost this document for similar queries
    boost_factor *= 1.1
    
if user_rejected_result:
    # Reduce score for similar queries
    boost_factor *= 0.9
```

**Benefits**:
- Personalized results
- Continuous improvement
- Better over time

## References

- [FAISS Documentation](https://github.com/facebookresearch/faiss/wiki)
- [Sentence Transformers](https://www.sbert.net/)
- [Information Retrieval Best Practices](https://nlp.stanford.edu/IR-book/)
- [RAG Patterns](https://www.pinecone.io/learn/retrieval-augmented-generation/)
