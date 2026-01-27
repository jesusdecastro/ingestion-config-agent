---
inclusion: always
---

# Documentation Organization Rule

## Critical Rule: No Docs in Root

**All documentation MUST live in `docs/` directory.**

### Allowed in Root

- `README.md` - Project overview only
- `pyproject.toml`, `uv.lock` - Package config
- `.gitignore`, `.pre-commit-config.yaml` - Tool config

### Must Be in docs/

- Status reports → `docs/status/`
- Development guides → `docs/development/`
- Architecture docs → `docs/design/`
- API specs → `docs/api/`
- User guides → `docs/guides/`

### Pre-commit Enforcement

A pre-commit hook checks for `.md` files in root (except README.md).

### When Creating Docs

```python
# ❌ Wrong
with open("FEATURE_SPEC.md", "w") as f:
    f.write(content)

# ✅ Correct
with open("docs/design/feature-spec.md", "w") as f:
    f.write(content)
```
