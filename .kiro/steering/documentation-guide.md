---
inclusion: fileMatch
fileMatchPattern: "**/docs/**"
keywords: ["documentation", "readme", "docstring", "docs", "guide", "manual"]
---

# Documentation Guide

## Critical Rules

- **All docs in `docs/`** (never root except README.md)
- **Update docs with every code change** (mandatory)
- **Concise Sphinx docstrings** (see docstring-enforcement.md)

## Doc Decision Tree

1. Public functions changed? → Update docstrings
2. User-facing behavior changed? → Update README
3. API endpoints changed? → Update OpenAPI spec
4. Setup changed? → Update installation docs
5. Features removed? → Remove related docs

## Quality Standards

- One-line summary (no fluff)
- Document non-obvious behavior only
- No redundant type information
- No verbose examples
