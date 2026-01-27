---
inclusion: always
keywords: ["docstring", "documentation", "sphinx", "comments"]
---

# Docstring Format: Concise Sphinx ONLY

## Template

```python
def function(param: Type) -> ReturnType:
    """One-line summary.

    :param param: Brief description (only if not obvious)
    :returns: What it returns
    :raises ExceptionType: When raised

    .. note::
       Non-obvious behavior only.
    """
```

## Rules

- One-line summary (no fluff)
- Document only non-obvious parameters
- No implementation details
- No redundant type information
- No verbose examples

## Critical

**NEVER** write tutorial-style docstrings. Keep them concise and professional.
