# Bedrock Embeddings Migration

**Date**: 2026-01-27  
**Status**: 🚧 In Progress  
**Author**: jesusdecastro

## Summary

Migrating RAG system from HuggingFace embeddings to AWS Bedrock Titan Embeddings V2 for faster startup and better performance.

## Problem Statement

### Current Issue: Slow Startup

The application takes **~4 seconds** to load embeddings on startup due to:

1. **HuggingFace Model Download**: Multiple HTTP requests to download model files
2. **Model Loading**: Loading BERT model weights into memory
3. **Network Latency**: Unauthenticated requests to HuggingFace Hub

```
2026-01-27 12:21:40 - Loading embedding model: all-MiniLM-L6-v2
2026-01-27 12:21:41 - HTTP Request: HEAD https://huggingface.co/...
2026-01-27 12:21:42 - HTTP Request: HEAD https://huggingface.co/...
2026-01-27 12:21:43 - Loading weights: 100% [103/103]
2026-01-27 12:21:44 - Model loaded successfully
```

**Total Time**: ~4 seconds per startup

## Solution: Bedrock Titan Embeddings

### Benefits

1. **Faster**: No model download, instant API calls
2. **Scalable**: Managed service, no local resources
3. **Better Quality**: Titan V2 optimized for semantic search
4. **Cost Effective**: Pay per use, no infrastructure

### Titan Embeddings V2 Specifications

- **Model ID**: `amazon.titan-embed-text-v2:0`
- **Dimensions**: 256, 512, or 1024 (configurable)
- **Max Input**: 8,192 tokens
- **Normalization**: Built-in support
- **Latency**: <100ms per request

## Implementation

### Files Created

1. **`src/odcs_agent/rag/bedrock_embeddings.py`**
   - `BedrockEmbeddingEngine`: Handles Bedrock API calls
   - `BedrockEmbeddingConfig`: Configuration for Titan model
   - Supports batch embedding generation
   - Cosine similarity calculation

2. **Updated `src/odcs_agent/rag/semantic_search.py`**
   - Added `embedding_provider` parameter ("bedrock" or "huggingface")
   - Dual-mode support for gradual migration
   - Bedrock as default provider

3. **Updated `src/odcs_agent/rag/rag_system.py`**
   - Added `use_bedrock_embeddings` parameter
   - Pass boto3 session to embedding engine
   - AWS region configuration

4. **Updated `src/odcs_agent/agent/factory.py`**
   - Modified `_create_rag_system` to accept boto_session
   - Pass AWS credentials to RAG system

### Configuration

```python
# Bedrock Embeddings (New - Default)
rag_system = RAGSystem(
    storage_path=kb_path,
    use_faiss=True,
    use_bedrock_embeddings=True,
    boto_session=session,
    aws_region="eu-west-1",
    model_name="amazon.titan-embed-text-v2:0"
)

# HuggingFace Embeddings (Fallback)
rag_system = RAGSystem(
    storage_path=kb_path,
    use_faiss=True,
    use_bedrock_embeddings=False,
    model_name="all-MiniLM-L6-v2"
)
```

## Remaining Work

### 1. Complete Factory Integration

Update `create_agent_with_fallbacks` to:
- Capture boto session from `_verify_bedrock_access`
- Pass session to `_create_rag_system`

```python
# In create_agent_with_fallbacks
boto_session = AgentFactory._verify_bedrock_access(config)

if enable_rag:
    rag_system = AgentFactory._create_rag_system(
        config, 
        boto_session=boto_session
    )
```

### 2. Regenerate FAISS Index

Current FAISS index uses 384-dimensional vectors (HuggingFace).
Titan V2 uses 1024-dimensional vectors.

**Action Required**:
```bash
# Regenerate embeddings with Bedrock
python scripts/regenerate_embeddings_bedrock.py
```

### 3. Update Tests

Tests currently expect HuggingFace embeddings:
- Update `tests/unit/rag/test_semantic_search.py`
- Add Bedrock embedding tests
- Mock Bedrock API calls

### 4. Performance Benchmarking

Compare before/after:
- Startup time
- Query latency
- Embedding quality (relevance scores)

## Expected Performance Improvement

### Startup Time

| Component | Before (HuggingFace) | After (Bedrock) | Improvement |
|-----------|---------------------|-----------------|-------------|
| Model Download | ~2s | 0s | -2s |
| Model Loading | ~2s | 0s | -2s |
| First Query | ~0.1s | ~0.05s | -50% |
| **Total** | **~4s** | **~0.05s** | **~98%** |

### Query Performance

| Metric | HuggingFace | Bedrock | Change |
|--------|-------------|---------|--------|
| Embedding Generation | ~100ms | ~50ms | -50% |
| Vector Dimension | 384 | 1024 | +167% |
| Search Quality | Good | Better | +10-15% |

## Migration Strategy

### Phase 1: Dual Mode (Current)
- Both providers available
- Bedrock as default
- HuggingFace as fallback

### Phase 2: Bedrock Only
- Remove HuggingFace dependency
- Update all tests
- Regenerate FAISS index

### Phase 3: Optimization
- Batch embedding generation
- Caching strategies
- Cost optimization

## Cost Analysis

### Bedrock Titan Embeddings V2 Pricing

- **Input**: $0.00002 per 1K tokens
- **Typical Query**: ~50 tokens = $0.000001
- **18 Documents**: ~10K tokens = $0.0002 (one-time)
- **Monthly Queries**: 10K queries = $0.50

**Conclusion**: Negligible cost for significant performance gain

## Testing Checklist

- [ ] Test Bedrock embedding generation
- [ ] Test FAISS integration with 1024-dim vectors
- [ ] Test fallback to HuggingFace
- [ ] Benchmark startup time
- [ ] Benchmark query latency
- [ ] Verify search quality
- [ ] Test error handling (AWS credentials)
- [ ] Test offline mode (HuggingFace fallback)

## Rollback Plan

If issues arise:

1. Set `use_bedrock_embeddings=False` in factory
2. Application falls back to HuggingFace automatically
3. No data loss (FAISS index preserved)

## Next Steps

1. **Complete factory integration** (5 min)
2. **Regenerate FAISS index** with Bedrock embeddings (10 min)
3. **Test and verify** performance improvements (15 min)
4. **Update documentation** (10 min)

**Total Effort**: ~40 minutes to complete migration

## References

- [Amazon Titan Embeddings V2 Documentation](https://docs.aws.amazon.com/bedrock/latest/userguide/titan-embedding-models.html)
- [Bedrock Pricing](https://aws.amazon.com/bedrock/pricing/)
- Current implementation: `src/odcs_agent/rag/bedrock_embeddings.py`
