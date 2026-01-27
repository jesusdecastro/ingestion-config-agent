# Git Workflow Guide

## Overview

This project uses conventional commits and a feature branch workflow to maintain a clean, semantic commit history.

## Conventional Commits

### Format

```
<type>(<scope>): <subject>

[optional body]

[optional footer]
```

### Types

| Type | Description | Example |
|------|-------------|---------|
| `feat` | New feature | `feat(agent): add custom template support` |
| `fix` | Bug fix | `fix(validation): correct enum validation` |
| `docs` | Documentation only | `docs(readme): update installation steps` |
| `style` | Code style (formatting, etc.) | `style(models): fix indentation` |
| `refactor` | Code refactoring | `refactor(storage): simplify local storage` |
| `perf` | Performance improvement | `perf(rag): optimize vector search` |
| `test` | Adding/updating tests | `test(models): add property-based tests` |
| `build` | Build system changes | `build(deps): update dependencies` |
| `ci` | CI/CD changes | `ci(github): add test workflow` |
| `chore` | Other changes | `chore(cleanup): remove unused files` |

### Scopes

| Scope | Description |
|-------|-------------|
| `agent` | Agent implementation and tools |
| `models` | Pydantic models and validators |
| `interface` | Streamlit UI components |
| `rag` | RAG system and knowledge base |
| `storage` | Storage abstractions |
| `templates` | Template management |
| `config` | Configuration management |
| `tests` | Test-related changes |
| `docs` | Documentation changes |
| `deps` | Dependency updates |

### Examples

#### Feature Addition
```bash
feat(agent): add support for custom templates

- Implement custom template loader
- Add template validation
- Update agent tools to use custom templates

Closes #123
```

#### Bug Fix
```bash
fix(validation): correct enum validation for ingestion types

The validator was not properly checking enum values against
the IngestionType enum. This fix ensures all values are validated.

Fixes #456
```

#### Documentation
```bash
docs(readme): update installation instructions

- Add UV package manager instructions
- Update AWS setup steps
- Add troubleshooting section
```

#### Refactoring
```bash
refactor(storage): simplify local storage implementation

- Remove duplicate code
- Consolidate file operations
- Improve error handling

No functional changes.
```

#### Breaking Change
```bash
feat(models)!: change validation API

BREAKING CHANGE: ValidationResult.errors is now a list of
ValidationError objects instead of strings.

Migration:
- Old: result.errors[0]
- New: result.errors[0].message
```

## Branch Strategy

### Main Branches

- **main**: Production-ready code
- **develop**: Integration branch (if using GitFlow)

### Feature Branches

```bash
# Create feature branch
git checkout -b feat/custom-templates

# Make changes
# ...

# Commit with conventional format
git commit -m "feat(agent): add custom template support"

# Push to remote
git push origin feat/custom-templates

# Create pull request
```

### Branch Naming

| Type | Pattern | Example |
|------|---------|---------|
| Feature | `feat/description` | `feat/custom-templates` |
| Bug fix | `fix/description` | `fix/enum-validation` |
| Documentation | `docs/description` | `docs/update-readme` |
| Refactoring | `refactor/description` | `refactor/storage-cleanup` |
| Performance | `perf/description` | `perf/optimize-search` |

## Workflow Steps

### 1. Start New Work

```bash
# Update main branch
git checkout main
git pull origin main

# Create feature branch
git checkout -b feat/your-feature
```

### 2. Make Changes

```bash
# Make your changes
# ...

# Check status
git status

# Stage changes
git add .

# Commit with conventional format
git commit -m "feat(scope): description"
```

### 3. Keep Branch Updated

```bash
# Fetch latest changes
git fetch origin

# Rebase on main (preferred)
git rebase origin/main

# Or merge (if rebase is problematic)
git merge origin/main
```

### 4. Push Changes

```bash
# Push to remote
git push origin feat/your-feature

# If rebased, force push (with lease for safety)
git push --force-with-lease origin feat/your-feature
```

### 5. Create Pull Request

1. Go to GitHub/GitLab
2. Create pull request from your branch to main
3. Fill in PR template
4. Request review
5. Address feedback
6. Merge when approved

## Pre-commit Checks

### Automatic Checks

Pre-commit hooks run automatically on `git commit`:

- Code formatting (Black, isort)
- Linting (flake8)
- Type checking (mypy)
- Commit message format (commitlint)

### Manual Checks

Run checks manually before committing:

```powershell
# Format code
.\make.ps1 format

# Run linters
.\make.ps1 lint

# Run tests
.\make.ps1 test

# Check everything
.\make.ps1 format
.\make.ps1 lint
.\make.ps1 test
```

## Commit Message Tips

### Good Commits

✅ **Clear and specific**
```bash
feat(agent): add support for custom templates
```

✅ **Explains why**
```bash
fix(validation): correct enum validation

The validator was not properly checking enum values,
causing invalid contracts to pass validation.
```

✅ **References issues**
```bash
feat(rag): implement semantic search caching

Closes #123
```

### Bad Commits

❌ **Too vague**
```bash
fix: bug fix
```

❌ **Multiple changes**
```bash
feat: add templates and fix validation and update docs
```

❌ **Wrong type**
```bash
chore(agent): add new feature  # Should be feat
```

## Pull Request Guidelines

### PR Title

Use conventional commit format:
```
feat(agent): add custom template support
```

### PR Description Template

```markdown
## Description
Brief description of changes

## Type of Change
- [ ] Bug fix (non-breaking change which fixes an issue)
- [ ] New feature (non-breaking change which adds functionality)
- [ ] Breaking change (fix or feature that would cause existing functionality to not work as expected)
- [ ] Documentation update

## Changes Made
- Change 1
- Change 2
- Change 3

## Testing
- [ ] Unit tests added/updated
- [ ] Property tests added/updated
- [ ] Integration tests added/updated
- [ ] Manual testing completed

## Checklist
- [ ] Code follows style guidelines
- [ ] Self-review completed
- [ ] Comments added for complex code
- [ ] Documentation updated
- [ ] No new warnings generated
- [ ] Tests pass locally
- [ ] Conventional commit format used

## Related Issues
Closes #123
Relates to #456
```

### Review Process

1. **Self-review**: Review your own changes first
2. **Request review**: Assign reviewers
3. **Address feedback**: Make requested changes
4. **Update PR**: Push new commits
5. **Approval**: Get required approvals
6. **Merge**: Squash and merge or rebase and merge

## Merge Strategies

### Squash and Merge (Recommended)

- Combines all commits into one
- Clean history on main branch
- Preserves conventional commit format

```bash
# GitHub does this automatically
# Result: Single commit with PR title as message
```

### Rebase and Merge

- Preserves individual commits
- Linear history
- Use when commits are well-structured

```bash
git rebase origin/main
git push --force-with-lease
```

### Merge Commit

- Creates merge commit
- Preserves branch history
- Use for long-lived feature branches

```bash
git merge --no-ff feat/your-feature
```

## Hotfix Workflow

For urgent production fixes:

```bash
# Create hotfix branch from main
git checkout main
git checkout -b fix/critical-bug

# Make fix
# ...

# Commit
git commit -m "fix(scope): critical bug description"

# Push and create PR
git push origin fix/critical-bug

# Fast-track review and merge
```

## Release Workflow

### Semantic Versioning

- **MAJOR**: Breaking changes (v2.0.0)
- **MINOR**: New features (v1.1.0)
- **PATCH**: Bug fixes (v1.0.1)

### Release Process

```bash
# Update CHANGELOG.md
# Update version in pyproject.toml

# Commit version bump
git commit -m "chore(release): bump version to 1.1.0"

# Tag release
git tag -a v1.1.0 -m "Release v1.1.0"

# Push tag
git push origin v1.1.0

# Create GitHub release
```

## Troubleshooting

### Commit Message Rejected

```bash
# Error: Commit message doesn't follow conventional format

# Fix: Amend commit message
git commit --amend -m "feat(scope): proper description"
```

### Pre-commit Hooks Failed

```bash
# Error: Pre-commit checks failed

# Fix issues
.\make.ps1 format
.\make.ps1 lint

# Retry commit
git commit
```

### Merge Conflicts

```bash
# Update branch
git fetch origin
git rebase origin/main

# Resolve conflicts in files
# ...

# Continue rebase
git add .
git rebase --continue

# Push changes
git push --force-with-lease
```

## Best Practices

### Commit Frequency

- Commit often, push when ready
- Each commit should be a logical unit
- Don't commit broken code

### Commit Size

- Keep commits focused and small
- One feature/fix per commit
- Split large changes into multiple commits

### Commit Messages

- Write in imperative mood ("add" not "added")
- First line ≤ 72 characters
- Body wraps at 72 characters
- Explain what and why, not how

### Branch Management

- Delete branches after merge
- Keep branches short-lived
- Rebase frequently to stay updated

### Code Review

- Review your own code first
- Respond to feedback promptly
- Be respectful and constructive
- Learn from reviews

## Resources

- [Conventional Commits](https://www.conventionalcommits.org/)
- [Semantic Versioning](https://semver.org/)
- [Keep a Changelog](https://keepachangelog.com/)
- [Git Best Practices](https://git-scm.com/book/en/v2)
