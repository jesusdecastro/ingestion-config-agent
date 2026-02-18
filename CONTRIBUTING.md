# Contributing to ODCS Agent

> **⚠️ POC Status**: This is a proof of concept project. The code is functional but not production-ready. Contributions are welcome, but please understand the experimental nature of this codebase.

Thank you for your interest in contributing to ODCS Agent! This document provides guidelines and instructions for contributing to the project.

## 🎯 Current Focus

As a POC, we're currently focused on:

1. **Core functionality**: Making the agent work reliably
2. **Documentation**: Keeping docs aligned with code
3. **Bug fixes**: Addressing critical issues
4. **Code cleanup**: Gradual refactoring and improvement

**Not currently prioritizing:**
- New features (unless critical)
- Performance optimization
- Production deployment
- Comprehensive testing (coming soon)

## ⚠️ Code Quality Expectations

**For POC contributions:**
- Functionality over perfection
- Working code over perfect code
- Quick iterations over extensive planning
- Document assumptions and limitations

**However, please still:**
- Follow basic coding standards
- Add docstrings to public functions
- Test your changes manually
- Update relevant documentation

## 📋 Table of Contents

- [Code of Conduct](#code-of-conduct)
- [Getting Started](#getting-started)
- [Development Workflow](#development-workflow)
- [Coding Standards](#coding-standards)
- [Testing Guidelines](#testing-guidelines)
- [Documentation](#documentation)
- [Pull Request Process](#pull-request-process)
- [Community](#community)

## 🤝 Code of Conduct

### Our Pledge

We are committed to providing a welcoming and inclusive environment for all contributors, regardless of experience level, background, or identity.

### Expected Behavior

- Be respectful and considerate
- Welcome newcomers and help them get started
- Provide constructive feedback
- Focus on what is best for the community
- Show empathy towards other community members

### Unacceptable Behavior

- Harassment, discrimination, or offensive comments
- Trolling, insulting, or derogatory remarks
- Publishing others' private information
- Any conduct that could be considered inappropriate in a professional setting

## 🚀 Getting Started

### Prerequisites

- Python 3.11+
- Node.js 18+
- AWS Account with Bedrock access
- Git

### Setup Development Environment

1. **Fork and clone the repository**
   ```bash
   git clone https://github.com/your-username/odcs-agent.git
   cd odcs-agent
   ```

2. **Setup Python environment**
   ```powershell
   .\make.ps1 setup
   ```

3. **Install Node.js dependencies**
   ```powershell
   .\make.ps1 web-install
   ```

4. **Configure AWS**
   ```powershell
   .\make.ps1 aws-login
   ```

5. **Run tests to verify setup**
   ```powershell
   .\make.ps1 test
   ```

## 🔄 Development Workflow

### Branch Strategy

- `main` - Production-ready code
- `develop` - Integration branch for features
- `feature/*` - New features
- `fix/*` - Bug fixes
- `docs/*` - Documentation updates

### Creating a Feature Branch

```bash
git checkout -b feature/your-feature-name
```

### Making Changes

1. **Make your changes** in small, logical commits
2. **Run tests** frequently: `.\make.ps1 test`
3. **Format code**: `.\make.ps1 format`
4. **Check quality**: `.\make.ps1 lint`

### Commit Messages

We use [Conventional Commits](https://www.conventionalcommits.org/):

```
<type>(<scope>): <subject>

<body>

<footer>
```

**Types:**
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation changes
- `style`: Code style changes (formatting)
- `refactor`: Code refactoring
- `test`: Adding or updating tests
- `chore`: Maintenance tasks

**Examples:**
```bash
feat(agent): add multi-language support for responses
fix(rag): correct FAISS index dimension mismatch
docs(readme): update installation instructions
```

## 📝 Coding Standards

### Python

- **Style**: PEP 8 with 88-character line limit
- **Type Hints**: Required for all functions
- **Docstrings**: Concise Sphinx format
- **Imports**: Organized (stdlib, third-party, local)

```python
def process_contract(contract_data: dict[str, Any]) -> DataContract:
    """
    Process and validate ODCS contract data.

    :param contract_data: Raw contract dictionary
    :returns: Validated DataContract instance
    :raises ValidationError: If contract is invalid
    """
    # Implementation
```

### TypeScript

- **Style**: ESLint + Prettier configuration
- **Types**: Explicit types, avoid `any`
- **Components**: Functional components with hooks
- **Naming**: PascalCase for components, camelCase for functions

```typescript
interface ContractProps {
  contract: DataContract;
  onSave: (contract: DataContract) => void;
}

export const ContractEditor: React.FC<ContractProps> = ({ contract, onSave }) => {
  // Implementation
};
```

### General Guidelines

- **No commented-out code** - Remove it or explain why it's there
- **No `# noqa` or `# type: ignore`** - Fix the root cause
- **Meaningful names** - Variables and functions should be self-documenting
- **Small functions** - Each function should do one thing well
- **DRY principle** - Don't repeat yourself

## 🧪 Testing Guidelines

### Test Structure

```
backend/tests/
├── unit/           # Unit tests (fast, isolated)
├── integration/    # Integration tests (slower, with dependencies)
└── property/       # Property-based tests (Hypothesis)
```

### Writing Tests

```python
import pytest
from backend.models.odcs_models import DataContract

def test_contract_validation():
    """Test that valid contracts pass validation."""
    contract_data = {
        "metadata": {...},
        "scheduling": {...},
        # ...
    }
    
    contract = DataContract(**contract_data)
    assert contract.metadata.api_version == "v1.0.0"

@pytest.mark.parametrize("field,value", [
    ("api_version", "invalid"),
    ("kind", ""),
])
def test_contract_validation_errors(field, value):
    """Test that invalid contracts raise ValidationError."""
    contract_data = {...}
    contract_data["metadata"][field] = value
    
    with pytest.raises(ValidationError):
        DataContract(**contract_data)
```

### Running Tests

```powershell
# All tests
.\make.ps1 test

# Specific test file
.\make.ps1 test backend/tests/unit/test_models.py

# With coverage
.\make.ps1 test-coverage

# Watch mode (for development)
pytest --watch
```

### Test Coverage

- **Target**: ≥90% coverage
- **Focus**: Critical paths and edge cases
- **Don't**: Test framework code or trivial getters/setters

## 📚 Documentation

### What to Document

- **Code**: Docstrings for all public functions and classes
- **Architecture**: Design decisions and system overview
- **Guides**: How-to guides for common tasks
- **API**: Endpoint documentation with examples

### Documentation Structure

```
docs/
├── design/         # Architecture and design documents
├── guides/         # User and developer guides
├── development/    # Development setup and tools
└── status/         # Project status and reports
```

### Writing Documentation

- **Clear and concise** - Get to the point quickly
- **Examples** - Show, don't just tell
- **Up-to-date** - Update docs when code changes
- **Accessible** - Write for your audience's level

### Updating Documentation

When making changes:
1. Update relevant documentation files
2. Update README.md if needed
3. Add examples if introducing new features
4. Update CHANGELOG.md

## 🔍 Pull Request Process

### Before Submitting

- [ ] Tests pass: `.\make.ps1 test`
- [ ] Code formatted: `.\make.ps1 format`
- [ ] Linting passes: `.\make.ps1 lint`
- [ ] Documentation updated
- [ ] Commit messages follow conventions
- [ ] Branch is up-to-date with `main`

### PR Template

```markdown
## Description
Brief description of changes

## Type of Change
- [ ] Bug fix
- [ ] New feature
- [ ] Breaking change
- [ ] Documentation update

## Testing
How was this tested?

## Checklist
- [ ] Tests pass
- [ ] Code formatted
- [ ] Documentation updated
- [ ] Conventional commits used
```

### Review Process

1. **Automated checks** run on PR creation
2. **Code review** by maintainers
3. **Feedback** addressed by contributor
4. **Approval** from at least one maintainer
5. **Merge** to main branch

### After Merge

- Your contribution will be included in the next release
- You'll be added to the contributors list
- Thank you! 🎉

## 🌟 Areas for Contribution

### Good First Issues

Look for issues labeled `good first issue`:
- Documentation improvements
- Test coverage increases
- Bug fixes with clear reproduction steps
- UI/UX enhancements

### High Priority

- Automated testing suite expansion
- CI/CD pipeline setup
- Terraform deployment modules
- Performance optimizations

### Feature Requests

- Schema versioning system
- Template marketplace
- Collaborative editing
- Contract diff/merge tools

## 💬 Community

### Getting Help

- **GitHub Issues**: For bugs and feature requests
- **Discussions**: For questions and ideas
- **Documentation**: Check docs/ first

### Asking Questions

When asking for help:
1. Search existing issues first
2. Provide context and details
3. Include error messages and logs
4. Share minimal reproduction steps

### Reporting Bugs

Use the bug report template:
- **Description**: What happened?
- **Expected**: What should happen?
- **Steps**: How to reproduce?
- **Environment**: OS, Python version, etc.
- **Logs**: Relevant error messages

### Suggesting Features

Use the feature request template:
- **Problem**: What problem does this solve?
- **Solution**: Proposed implementation
- **Alternatives**: Other approaches considered
- **Impact**: Who benefits from this?

## 🏆 Recognition

Contributors are recognized in:
- README.md contributors section
- Release notes
- Project documentation

Thank you for contributing to ODCS Agent! 🙏

---

**Questions?** Open an issue or start a discussion on GitHub.
