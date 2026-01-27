---
inclusion: always
keywords:
  [
    "python",
    "type hints",
    "async",
    "security",
    "error handling",
    "testing",
    "documentation",
  ]
---

# Core Principles

## Code Quality

- PEP 8, 88-char limit, type hints required (Python 3.11+)
- **NEVER** use `# noqa`, `# type: ignore` - fix root causes
- Modern types: `list[str]`, `typing.Self`, `Protocol`

## Error Handling

- Custom exception hierarchy with context
- Structured logging (JSON) with correlation IDs
- Levels: DEBUG/INFO/WARNING/ERROR

## Testing

- pytest + pytest-asyncio + Hypothesis
- Target ≥90% coverage
- Use `@pytest.mark.parametrize` and fixtures

## Security

- No hardcoded secrets (use env vars/secret managers)
- Validate all inputs
- Never log PII/tokens

## Documentation

- **MANDATORY**: Update docs with every code change
- All docs in `docs/` (never root except README.md)
- Concise Sphinx docstrings only
