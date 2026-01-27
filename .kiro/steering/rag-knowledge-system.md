---
inclusion: manual
keywords: ["rag", "knowledge", "odcs", "retrieval"]
---

# RAG Knowledge System for ODCS

## Knowledge Base Structure
```
data/knowledge_base/
├── schemas/           # ODCS schema definitions
├── examples/          # Complete ODCS examples  
├── documentation/     # ODCS specification docs
├── best_practices/    # Guidelines and patterns
├── templates/         # Reusable ODCS templates
├── tutorials/         # Step-by-step guides
└── index.json        # Knowledge base metadata
```

## RAG Implementation Strategy

### Vector Store
- **Local Dev**: FAISS with sentence-transformers
- **Production**: AWS OpenSearch or Pinecone
- **Embeddings**: all-MiniLM-L6-v2 (multilingual support)

### Document Processing
- **Chunking**: Semantic chunking by ODCS sections
- **Metadata**: Section type, complexity level, use case
- **Indexing**: Hierarchical (schema → section → field)

### Retrieval Strategy
- **Hybrid Search**: Vector similarity + keyword matching
- **Context Ranking**: Relevance + user experience level
- **Dynamic Context**: Adapt to current ODCS section being edited

## Knowledge Categories

### 1. Schema Definitions
- Core ODCS schema structure
- Field definitions and constraints
- Validation rules and examples
- Version compatibility matrix

### 2. Complete Examples
- Industry-specific ODCS files
- Complexity levels (basic, intermediate, advanced)
- Common patterns and anti-patterns
- Real-world use cases

### 3. Documentation
- Official ODCS specification
- Field-by-field explanations
- Integration guidelines
- Migration guides

### 4. Best Practices
- Naming conventions
- Structure organization
- Performance considerations
- Security guidelines

### 5. Templates
- Starter templates by industry
- Section-specific templates
- Validation rule templates
- Integration patterns

## RAG Tool Functions

### Core Retrieval Tools
```python
def search_odcs_knowledge(query: str, section: str = None) -> List[Document]
def get_field_examples(field_name: str) -> List[Example]
def find_similar_schemas(current_schema: dict) -> List[Schema]
def get_validation_rules(section: str) -> List[ValidationRule]
```

### Context-Aware Tools
```python
def suggest_next_sections(current_progress: dict) -> List[Section]
def validate_against_examples(user_input: dict) -> ValidationResult
def get_progressive_help(user_level: str, section: str) -> Help
def find_integration_patterns(target_system: str) -> List[Pattern]
```

## Context Engineering Integration

### Token Optimization
- **Offloading**: Store full documents externally, provide summaries
- **Reduction**: Compress conversation history periodically
- **Retrieval**: Load knowledge on-demand by section
- **Isolation**: Separate RAG contexts by task domain

### Performance Considerations
- **Caching**: Cache frequent queries and results
- **Filtering**: Pre-filter by section/complexity before vector search
- **Token Limits**: Prioritize most relevant knowledge
- **Async Processing**: Background knowledge updates and indexing