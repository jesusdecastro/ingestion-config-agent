# Project Structure

This document describes the organization of the ODCS Agent codebase.

## Directory Layout

```
odcs-agent-guide/
├── .github/                    # GitHub workflows and templates (future)
├── .kiro/                      # Kiro IDE configuration
├── data/                       # Local data storage (gitignored)
│   ├── knowledge_base/         # RAG knowledge base
│   ├── models/                 # Downloaded ML models
│   └── templates/              # ODCS templates by industry/category
├── docs/                       # All documentation
│   ├── design/                 # Architecture and design docs
│   ├── development/            # Development guides
│   ├── guides/                 # User guides
│   └── status/                 # Status reports and updates
├── examples/                   # Example scripts and demos
│   ├── agent_demo.py           # Agent functionality demo
│   ├── error_handling_demo.py  # Error handling examples
│   ├── poc_demo.py             # POC validation demo
│   ├── template_storage_demo.py
│   └── version_storage_demo.py
├── logs/                       # Application logs (gitignored)
├── scripts/                    # Utility scripts
│   ├── generate_rag_knowledge.py  # Generate RAG knowledge base
│   └── setup_environment.py       # Environment setup
├── src/odcs_agent/             # Main package source code
│   ├── agent/                  # Strands Agent implementation
│   │   ├── factory.py          # Agent factory
│   │   ├── odcs_agent.py       # Main agent class
│   │   ├── tools.py            # Agent tools
│   │   └── README.md           # Agent documentation
│   ├── interface/              # Streamlit web interface
│   │   ├── components/         # UI components
│   │   ├── session_manager.py  # Session management
│   │   ├── state_manager.py    # State management
│   │   ├── streamlit_app.py    # Main app (legacy)
│   │   └── streamlit_app_ide.py # IDE interface
│   ├── models/                 # Pydantic models and validators
│   │   ├── base.py             # Base models
│   │   ├── import_export.py    # Import/export utilities
│   │   ├── minimal_contract.py # Minimal contract models
│   │   ├── odcs_models.py      # Full ODCS models
│   │   ├── source.py           # Source models
│   │   ├── system_models.py    # System models
│   │   ├── target.py           # Target models
│   │   └── validators.py       # Validation logic
│   ├── rag/                    # RAG system
│   │   ├── faiss_store.py      # FAISS vector store
│   │   ├── knowledge_base.py   # Knowledge base management
│   │   ├── models.py           # RAG models
│   │   ├── rag_system.py       # Main RAG system
│   │   └── semantic_search.py  # Semantic search engine
│   ├── storage/                # Storage abstractions
│   │   ├── base.py             # Base storage interfaces
│   │   ├── cli.py              # CLI utilities
│   │   ├── initialization.py   # Storage initialization
│   │   ├── knowledge_base_storage.py
│   │   ├── local.py            # Local file storage
│   │   ├── local_impl.py       # Local implementations
│   │   ├── sample_data.py      # Sample data generation
│   │   ├── template_storage.py # Template storage
│   │   └── version_storage.py  # Version control
│   ├── templates/              # Template management
│   │   ├── analyzer.py         # Template analysis
│   │   ├── documentation_generator.py
│   │   ├── generator.py        # Template generation
│   │   ├── manager.py          # Template manager
│   │   ├── model_example_generator.py
│   │   ├── models.py           # Template models
│   │   └── odcs_documentation_generator.py
│   ├── cli.py                  # CLI interface
│   ├── config.py               # Configuration management
│   ├── environment.py          # Environment validation
│   └── __init__.py             # Package initialization
├── tests/                      # Test suite
│   ├── agent/                  # Agent tests
│   ├── integration/            # Integration tests
│   ├── property/               # Property-based tests
│   ├── templates/              # Template tests
│   ├── unit/                   # Unit tests
│   │   ├── interface/          # Interface tests
│   │   ├── rag/                # RAG tests
│   │   ├── storage/            # Storage tests
│   │   └── templates/          # Template tests
│   └── conftest.py             # Pytest configuration
├── .commitlintrc.json          # Commit message linting
├── .env.example                # Environment variables example
├── .gitignore                  # Git ignore patterns
├── .pre-commit-config.yaml     # Pre-commit hooks
├── CHANGELOG.md                # Version history
├── CONTRIBUTING.md             # Contribution guidelines
├── make.ps1                    # PowerShell build script
├── pyproject.toml              # Python project configuration
├── README.md                   # Project overview
├── requirements.txt            # Python dependencies
├── run_ide.py                  # IDE entry point
├── setup.ps1                   # Setup script (legacy)
├── start_ide.ps1               # Quick start script
└── uv.lock                     # UV lock file

```

## Key Directories

### Source Code (`src/odcs_agent/`)

The main package containing all application code:

- **agent/**: Strands Agent implementation with tools and factory
- **interface/**: Streamlit web interface with components
- **models/**: Pydantic models for ODCS validation
- **rag/**: RAG system for knowledge retrieval
- **storage/**: Storage abstractions (local/S3)
- **templates/**: Template management and generation

### Tests (`tests/`)

Comprehensive test suite:

- **unit/**: Unit tests for individual components
- **property/**: Property-based tests using Hypothesis
- **integration/**: Integration tests
- **agent/**: Agent-specific tests
- **templates/**: Template tests

### Documentation (`docs/`)

All project documentation:

- **design/**: Architecture and design documents
- **development/**: Development guides and best practices
- **guides/**: User guides and tutorials
- **status/**: Status reports and updates

### Data (`data/`)

Local data storage (gitignored):

- **knowledge_base/**: RAG knowledge base with FAISS index
- **models/**: Downloaded ML models (sentence-transformers)
- **templates/**: ODCS templates organized by industry and category

### Scripts (`scripts/`)

Utility scripts:

- **generate_rag_knowledge.py**: Generate RAG knowledge base from models
- **setup_environment.py**: Environment setup and validation

### Examples (`examples/`)

Example scripts demonstrating functionality:

- **agent_demo.py**: Agent functionality
- **poc_demo.py**: POC validation
- **error_handling_demo.py**: Error handling
- **template_storage_demo.py**: Template storage
- **version_storage_demo.py**: Version control

## Entry Points

### Main Application

- **run_ide.py**: Primary entry point for the IDE interface
- **start_ide.ps1**: Quick start script for Windows

### Build and Development

- **make.ps1**: Comprehensive build script with commands for:
  - AWS setup and validation
  - Dependency management with UV
  - Running tests
  - Code quality checks
  - Application startup

### Setup

- **setup.ps1**: Legacy setup script (use make.ps1 instead)

## Configuration Files

### Python

- **pyproject.toml**: Project metadata, dependencies, tool configuration
- **requirements.txt**: Python dependencies
- **uv.lock**: UV lock file for reproducible builds

### Development Tools

- **.pre-commit-config.yaml**: Pre-commit hooks configuration
- **.commitlintrc.json**: Commit message linting rules
- **.gitignore**: Git ignore patterns

### Environment

- **.env.example**: Example environment variables
- **.env**: Local environment variables (gitignored)

## Naming Conventions

### Python Code

- **Modules**: `snake_case` (e.g., `odcs_agent.py`)
- **Classes**: `PascalCase` (e.g., `ODCSAgent`)
- **Functions**: `snake_case` (e.g., `validate_contract`)
- **Constants**: `UPPER_CASE` (e.g., `MAX_RETRIES`)
- **Private**: `_leading_underscore` (e.g., `_internal_method`)

### Files and Directories

- **Directories**: `snake_case` (e.g., `knowledge_base/`)
- **Python files**: `snake_case.py` (e.g., `odcs_agent.py`)
- **Test files**: `test_*.py` (e.g., `test_validators.py`)
- **Documentation**: `kebab-case.md` (e.g., `project-structure.md`)

## Import Conventions

### Absolute Imports

Always use absolute imports from the package root:

```python
from odcs_agent.models import ContractMetadata
from odcs_agent.agent import create_minimal_agent
from odcs_agent.storage.local import LocalFileStorage
```

### Relative Imports

Avoid relative imports except within the same subpackage:

```python
# Within odcs_agent/models/
from .base import ODCSBaseModel  # OK
from .validators import ODCSValidator  # OK
```

## Development Workflow

1. **Setup**: `.\make.ps1 setup`
2. **Install dependencies**: `.\make.ps1 install`
3. **Run tests**: `.\make.ps1 test`
4. **Format code**: `.\make.ps1 format`
5. **Lint code**: `.\make.ps1 lint`
6. **Run application**: `.\make.ps1 run-ide`

## Best Practices

### Code Organization

- One class per file (except small related classes)
- Group related functionality in subpackages
- Keep modules focused and cohesive
- Use `__init__.py` for public API exports

### Testing

- Test files mirror source structure
- One test file per source file
- Use fixtures for common setup
- Property-based tests for validation logic

### Documentation

- All docs in `docs/` directory
- Concise Sphinx-style docstrings
- Update docs with code changes
- Keep README.md focused on overview

### Version Control

- Use conventional commits
- Keep commits atomic and focused
- Write descriptive commit messages
- Reference issues in commits
