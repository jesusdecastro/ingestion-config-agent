# ODCS Agent Guide

An intelligent LLM-powered assistant for creating ODCS (Open Data Contract Standard) DataContracts. This system combines Strands Agents framework with a Streamlit web interface to guide users through the creation of valid DataContracts for data products deployed on Databricks and AWS.

## Features

- **Intelligent Guidance**: LLM-powered agent provides contextual assistance and suggestions
- **Progressive Interface**: Adapts to different user experience levels (beginner, intermediate, advanced)
- **Real-time Validation**: Pydantic-based validation with immediate feedback
- **Template System**: Predefined templates and examples for common use cases
- **RAG Integration**: Access to ODCS documentation, examples, and best practices
- **Multi-format Export**: Generate DataContracts in JSON and YAML formats
- **AWS Integration**: Designed for deployment on AWS with Terraform infrastructure

## Quick Start

### Prerequisites

- Python 3.11 or higher
- UV package manager (recommended) or pip
- AWS CLI configured with SSO (for AI features)

### Installation

1. **Clone the repository**
   ```powershell
   git clone <repository-url>
   cd odcs-agent-guide
   ```

2. **Complete setup (recommended)**
   ```powershell
   # Installs UV, creates venv, installs dependencies, validates AWS
   .\make.ps1 setup
   ```

3. **Configure AWS credentials**
   ```powershell
   # Login to AWS SSO
   .\make.ps1 aws-login
   
   # Validate environment
   .\make.ps1 validate
   ```

4. **Run the application**
   ```powershell
   # Start the IDE
   .\make.ps1 run-ide
   
   # Or use the quick start script
   .\start_ide.ps1
   ```

The application will open automatically in your browser at `http://localhost:8501`

### Quick Commands

```powershell
.\make.ps1 help              # Show all available commands
.\make.ps1 quickstart        # Complete setup and start
.\make.ps1 test              # Run tests
.\make.ps1 format            # Format code
.\make.ps1 lint              # Check code quality
```

### Without AI Features

The IDE works without AWS credentials for:
- Template selection and browsing
- Contract editing and validation
- Session management
- Manual ODCS validation

AI-powered features (contextual help, suggestions) require valid AWS credentials.

## Project Structure

```
odcs-agent-guide/
├── src/odcs_agent/           # Main package
│   ├── models/               # Pydantic models and validators
│   ├── agent/                # Strands Agent implementation
│   ├── interface/            # Streamlit web interface
│   ├── rag/                  # RAG system for knowledge base
│   ├── templates/            # Template management system
│   ├── storage/              # Storage abstraction (local/S3)
│   └── config.py             # Configuration management
├── tests/                    # Test suite
│   ├── unit/                 # Unit tests
│   ├── property/             # Property-based tests
│   └── integration/          # Integration tests
├── data/                     # Local data storage
│   ├── templates/            # ODCS templates
│   ├── knowledge_base/       # RAG knowledge base
│   └── storage/              # Local file storage
├── infrastructure/           # Terraform modules (future)
└── docs/                     # Documentation
```

## Development

### Build System

The project uses `make.ps1` as the primary build script:

```powershell
# Setup and installation
.\make.ps1 setup              # Complete environment setup
.\make.ps1 install            # Install dependencies
.\make.ps1 sync               # Sync with uv.lock

# Running the application
.\make.ps1 run-ide            # Start IDE interface
.\make.ps1 run-debug          # Start with debug logging

# Testing
.\make.ps1 test               # Run all tests
.\make.ps1 test-unit          # Run unit tests only
.\make.ps1 test-coverage      # Run with coverage report

# Code quality
.\make.ps1 format             # Format code (black, isort)
.\make.ps1 lint               # Check code quality
.\make.ps1 clean              # Clean temporary files

# AWS validation
.\make.ps1 aws-check          # Check AWS CLI setup
.\make.ps1 aws-login          # Login to AWS SSO
.\make.ps1 aws-test-claude    # Test Claude access
.\make.ps1 validate           # Complete validation
```

### Code Quality Tools

The project uses several tools to maintain code quality:

- **Black**: Code formatting (88 char line length)
- **isort**: Import sorting
- **flake8**: Linting
- **mypy**: Type checking
- **pre-commit**: Git hooks for quality checks
- **pytest**: Testing framework
- **hypothesis**: Property-based testing

### Pre-commit Hooks

Install pre-commit hooks to automatically check code quality:

```powershell
pre-commit install
```

Hooks will run automatically on `git commit`. Run manually:

```powershell
pre-commit run --all-files
```

### Testing Strategy

The project uses a dual testing approach:

1. **Unit Tests** (`tests/unit/`): Specific examples and edge cases
2. **Property-Based Tests** (`tests/property/`): Universal properties using Hypothesis
3. **Integration Tests** (`tests/integration/`): End-to-end workflows

Target: ≥90% code coverage

### Conventional Commits

This project follows [Conventional Commits](https://www.conventionalcommits.org/):

```
<type>(<scope>): <subject>

<body>

<footer>
```

**Types**: feat, fix, docs, style, refactor, perf, test, build, ci, chore

**Scopes**: agent, models, interface, rag, storage, templates, config, tests, docs

**Examples**:
```bash
feat(agent): add support for custom templates
fix(validation): correct enum validation for ingestion types
docs(readme): update installation instructions
```

See [CONTRIBUTING.md](CONTRIBUTING.md) for detailed guidelines.

## Architecture

### Core Components

1. **ODCS Agent**: LLM-powered assistant using Strands Agents framework
2. **Streamlit Interface**: Progressive web interface for different user levels
3. **Pydantic Validators**: Deterministic validation of ODCS structure and fields
4. **RAG System**: Knowledge base with ODCS documentation and examples
5. **Template System**: Predefined and custom templates for common use cases
6. **Storage Abstraction**: Unified interface for local and cloud storage

### Data Flow

1. User interacts with Streamlit interface
2. Agent processes requests using LLM and tools
3. RAG system provides contextual knowledge
4. Pydantic validators ensure data quality
5. Templates provide starting points and examples
6. Storage system persists configurations and documents

## Deployment

### Local Development
- File-based storage
- Local vector store (FAISS)
- Development server

### AWS Production
- S3 for storage
- Bedrock for LLM
- ECS Fargate for compute
- Terraform for infrastructure

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make changes with tests
4. Run quality checks: `make lint type-check test`
5. Submit a pull request

## License

[License information to be added]

## Support

For questions and support, please contact the ODCS team at odcs-team@example.com