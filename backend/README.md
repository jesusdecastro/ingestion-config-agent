# Backend - Python ODCS Agent

AI-powered agent for generating and validating ODCS DataContracts using AWS Bedrock.

## Structure

```
backend/
├── agent/        # Strands Agent implementation
├── models/       # Pydantic ODCS models
├── rag/          # RAG knowledge base system
├── storage/      # Storage abstraction
├── templates/    # Template management
├── scripts/      # Utility scripts
├── tests/        # All tests
└── config.py     # Configuration
```

## Key Components

### Agent (`agent/`)
- Strands Agent orchestration
- Tool coordination
- Context management
- LLM integration with AWS Bedrock

### Models (`models/`)
- ODCS Pydantic models
- Data validation
- Schema definitions

### RAG (`rag/`)
- Vector search (FAISS)
- Document retrieval
- Semantic search
- Knowledge base management

### Storage (`storage/`)
- Abstracted storage layer
- Local file support
- S3 support (production)

### Templates (`templates/`)
- Template generation
- Example contracts
- Documentation generation

## Running

```powershell
# Start Python bridge
.\make.ps1 python-bridge

# Run tests
.\make.ps1 test

# Format code
.\make.ps1 format

# Check quality
.\make.ps1 lint
```

## Testing

```powershell
# All tests
.\make.ps1 test

# Unit tests only
.\make.ps1 test-unit

# With coverage
.\make.ps1 test-coverage
```

## Configuration

See `.env` file for:
- AWS credentials
- LLM model settings
- Storage configuration
- RAG parameters

## API Endpoints

See [ARCHITECTURE.md](../docs/ARCHITECTURE.md) for full API documentation.

Key endpoints:
- `POST /agent/chat` - Chat with agent
- `POST /agent/validate` - Validate contract
- `POST /projects/create` - Create project
- `GET /projects/list` - List projects
