# Changelog

All notable changes to ODCS Agent will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

> **⚠️ POC Status**: This project is in Proof of Concept stage. Versions below 1.0.0 are experimental and may have breaking changes without notice.

## [Unreleased]

### Planned
- Comprehensive test suite (unit, integration, property-based)
- CI/CD pipeline with GitHub Actions
- Better error handling and retry logic
- Code quality improvements (linting, refactoring)
- Performance optimizations

## [0.1.0] - 2026-02-18 - Initial POC Release

> **⚠️ Proof of Concept**: This release demonstrates core functionality but is not production-ready. Known limitations include minimal error handling, no automated tests, and incomplete edge case coverage.

### Added
- Multi-language support for agent responses (English, Spanish, French)
- Response templates system with automatic language detection
- Knowledge base reingestion script with SSL bypass
- Comprehensive ODCS documentation (23 documents)
- FAISS vector store with Bedrock Titan embeddings

### Changed
- Agent now uses Strands `structured_output()` and `stream_async()` methods
- Corrected Pydantic field names in agent prompts
- Updated knowledge base to align with actual Pydantic schema

### Fixed
- Agent Strands API usage (removed non-existent `invoke()` method)
- Pydantic validation errors in generated contracts
- SSL certificate issues for corporate networks
- Knowledge base documentation inconsistencies

## [0.1.0] - 2026-02-18

### Added
- Initial proof of concept release
- Strands Agents framework integration
- AWS Bedrock (Claude Sonnet 4.5, Titan Embeddings)
- RAG system with FAISS vector store
- Pydantic validation for ODCS v1.0.0
- Interactive IDE with Monaco editor
- Proposal system for reviewing changes
- Session management
- Template system (5 templates)
- Make.ps1 build system
- Comprehensive documentation

### Components
- React + TypeScript frontend (Vite)
- Node.js API server (Express)
- FastAPI Python bridge
- ODCS Agent core (Strands)
- RAG knowledge base (23 documents)
- Pydantic models for validation

### Infrastructure
- Local development environment
- AWS SSO authentication
- Hot reload for development

---

## Version History

### 2026-02-18: Agent Fixes and Multi-language Support
- Fixed Strands API usage
- Added multi-language response templates
- Reingested knowledge base with correct schema
- Consolidated documentation

### 2026-02-02: Python Bridge Improvements
- Fixed endpoint routing
- Improved error handling
- Better AWS credential management

### 2026-01-30: Major Feature Additions
- Template system implementation
- Knowledge base improvements
- Proposal flow enhancements
- RAG system optimizations
- Editor improvements
- Server startup fixes

### 2026-01-29: Repository Preparation
- Initial repository setup
- Documentation structure
- Development environment configuration

---

## Migration Guide

### From Pre-0.1.0 to 0.1.0

**Breaking Changes:**
- Agent now requires Strands `structured_output()` instead of `invoke()`
- Pydantic field names changed (e.g., `scheduleCronExpression` → `schedule.cron`)

**Migration Steps:**
1. Update agent code to use new Strands methods
2. Reingest knowledge base: `.\make.ps1 reingest-kb`
3. Restart server: `.\make.ps1 server`
4. Test contract generation

---

## Deprecations

### Removed in 0.1.0
- Old `invoke()` method (use `structured_output()` or `stream_async()`)
- Incorrect Pydantic field names in prompts
- Obsolete knowledge base documents

---

## Security

### 0.1.0
- AWS SSO authentication required
- No hardcoded credentials
- Environment variable configuration
- SSL certificate validation (can be bypassed for corporate networks)

---

## Known Issues

### 0.1.0
- Limited to 23 documents in knowledge base
- No automated testing suite yet
- No CI/CD pipeline
- Local storage only (no S3 integration)
- Single-user sessions (no collaboration)

---

## Roadmap

See [docs/status/2026-02-18-agent-fixes.md](status/2026-02-18-agent-fixes.md) for current status and next steps.

### Planned for 0.2.0
- Automated testing suite (90%+ coverage)
- CI/CD pipeline with GitHub Actions
- Improved error handling and retry logic
- Schema versioning support

### Planned for 0.3.0
- Template marketplace
- Collaborative editing
- Contract diff/merge tools
- S3 storage integration

### Planned for 1.0.0
- Production-ready deployment
- Terraform modules
- Multi-region support
- Enterprise features (SSO, RBAC, audit logs)

---

**For detailed technical changes, see individual commit messages and [docs/status/](status/) directory.**
