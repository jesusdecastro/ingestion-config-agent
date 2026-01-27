# Contributing to ODCS Agent

Thank you for your interest in contributing to ODCS Agent! This document provides guidelines and instructions for contributing.

## Development Setup

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd odcs-agent-guide
   ```

2. **Set up environment**
   ```powershell
   # Windows PowerShell
   .\make.ps1 setup
   ```

3. **Activate virtual environment**
   ```powershell
   .venv\Scripts\Activate.ps1
   ```

4. **Install development dependencies**
   ```powershell
   .\make.ps1 install
   ```

## Conventional Commits

This project uses [Conventional Commits](https://www.conventionalcommits.org/) for commit messages.

### Commit Message Format

```
<type>(<scope>): <subject>

<body>

<footer>
```

### Types

- **feat**: New feature
- **fix**: Bug fix
- **docs**: Documentation changes
- **style**: Code style changes (formatting, missing semicolons, etc.)
- **refactor**: Code refactoring
- **perf**: Performance improvements
- **test**: Adding or updating tests
- **build**: Build system or dependency changes
- **ci**: CI/CD changes
- **chore**: Other changes that don't modify src or test files

### Examples

```bash
feat(agent): add support for custom templates
fix(validation): correct enum validation for ingestion types
docs(readme): update installation instructions
test(models): add property-based tests for validators
refactor(storage): simplify local storage implementation
```

### Scope Guidelines

- **agent**: Agent implementation and tools
- **models**: Pydantic models and validators
- **interface**: Streamlit UI components
- **rag**: RAG system and knowledge base
- **storage**: Storage abstractions
- **templates**: Template management
- **config**: Configuration management
- **tests**: Test-related changes

## Code Quality Standards

### Python Style

- Follow PEP 8
- Line length: 88 characters (Black default)
- Type hints required for all functions
- Use Python 3.11+ features

### Before Committing

```powershell
# Format code
.\make.ps1 format

# Run linters
.\make.ps1 lint

# Run tests
.\make.ps1 test

# Check coverage
.\make.ps1 test-coverage
```

### Pre-commit Hooks

The project uses pre-commit hooks to ensure code quality:

```powershell
# Install hooks
pre-commit install

# Run manually
pre-commit run --all-files
```

## Testing

### Test Structure

- `tests/unit/`: Unit tests for individual components
- `tests/property/`: Property-based tests using Hypothesis
- `tests/integration/`: Integration tests

### Writing Tests

```python
import pytest
from odcs_agent.models import ContractMetadata

def test_metadata_validation():
    """Test metadata validation with valid data."""
    metadata = ContractMetadata(
        id="test-contract",
        version="1.0.0",
        owner="test-team"
    )
    assert metadata.id == "test-contract"
```

### Property-Based Tests

```python
from hypothesis import given, strategies as st
from odcs_agent.models.validators import ODCSValidator

@given(st.text(min_size=1))
def test_validator_determinism(contract_id: str):
    """Validator should produce consistent results."""
    validator = ODCSValidator()
    # Test implementation
```

## Documentation

### Docstring Format

Use concise Sphinx-style docstrings:

```python
def validate_contract(contract: dict) -> ValidationResult:
    """Validate ODCS DataContract.

    :param contract: Contract data to validate
    :returns: Validation result with errors and warnings
    :raises ValidationError: If contract structure is invalid
    """
```

### Documentation Location

- All documentation in `docs/` directory
- Design docs: `docs/design/`
- User guides: `docs/guides/`
- Development docs: `docs/development/`
- Status reports: `docs/status/`

## Pull Request Process

1. **Create a feature branch**
   ```bash
   git checkout -b feat/your-feature-name
   ```

2. **Make your changes**
   - Write code following style guidelines
   - Add tests for new functionality
   - Update documentation

3. **Commit with conventional commits**
   ```bash
   git commit -m "feat(scope): add new feature"
   ```

4. **Push and create PR**
   ```bash
   git push origin feat/your-feature-name
   ```

5. **PR Requirements**
   - All tests passing
   - Code coverage maintained (≥90%)
   - Documentation updated
   - Conventional commit format
   - No linting errors

## Project Structure

```
odcs-agent-guide/
├── src/odcs_agent/      # Main package
│   ├── agent/           # Agent implementation
│   ├── models/          # Pydantic models
│   ├── interface/       # Streamlit UI
│   ├── rag/             # RAG system
│   ├── storage/         # Storage abstractions
│   └── templates/       # Template management
├── tests/               # Test suite
├── docs/                # Documentation
├── examples/            # Example scripts
├── scripts/             # Utility scripts
└── data/                # Local data storage
```

## Getting Help

- Check existing issues and documentation
- Ask questions in discussions
- Contact: odcs-team@example.com

## License

By contributing, you agree that your contributions will be licensed under the project's license.
