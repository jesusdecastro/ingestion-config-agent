# ODCS Agent - AI-Powered DataContract Assistant

> **Proof of Concept**: AI agent for generating and validating ODCS (Open Data Contract Standard) DataContracts using AWS Bedrock and Strands Agents framework.

[![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![TypeScript](https://img.shields.io/badge/TypeScript-5.0+-blue.svg)](https://www.typescriptlang.org/)
[![AWS Bedrock](https://img.shields.io/badge/AWS-Bedrock-orange.svg)](https://aws.amazon.com/bedrock/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

## 📋 Table of Contents

- [Overview](#overview)
- [Key Features](#key-features)
- [Architecture](#architecture)
- [Quick Start](#quick-start)
- [Documentation](#documentation)
- [Project Structure](#project-structure)
- [Contributing](#contributing)
- [License](#license)

## 🎯 Overview

ODCS Agent is an intelligent assistant that helps data engineers create, validate, and manage ODCS DataContracts for Databricks and AWS environments. It combines:

- **AI-Powered Generation**: Uses Claude Sonnet 4.5 via AWS Bedrock to generate production-ready contracts
- **RAG System**: Retrieves relevant ODCS specifications and examples using FAISS vector search
- **Real-time Validation**: Validates contracts against Pydantic models with immediate feedback
- **Interactive IDE**: Web-based editor with proposal system for reviewing and accepting changes
- **Multi-language Support**: Responds in English, Spanish, or French based on user input

### What is ODCS?

[ODCS (Open Data Contract Standard)](https://github.com/bitol-io/open-data-contract-standard) is a specification for defining data contracts that describe:
- Data structure and schema
- Data quality rules
- Ownership and governance
- Ingestion schedules and sources
- Transformation logic

## ✨ Key Features

### 🤖 Intelligent Agent
- **Context-Aware**: Understands current editor content and conversation history
- **Tool-Augmented**: Uses specialized tools for documentation search, validation, and template loading
- **Streaming Responses**: Real-time feedback as the agent generates contracts
- **Multi-turn Conversations**: Maintains context across multiple interactions

### 📚 RAG Knowledge Base
- **23 ODCS Documents**: Comprehensive specifications, examples, and best practices
- **Semantic Search**: FAISS vector store with Bedrock Titan embeddings (1024 dimensions)
- **Quality Scoring**: Ranks results by relevance and confidence
- **Auto-Reingestion**: Easy updates when documentation changes

### ✅ Validation System
- **Pydantic Models**: Strict validation against ODCS v1.0.0 schema
- **Detailed Errors**: Clear, actionable error messages with fix suggestions
- **Field-Level Validation**: Validates individual sections and fields
- **Production-Ready**: Ensures generated contracts are immediately usable

### 🎨 Interactive IDE
- **Monaco Editor**: Full-featured YAML editor with syntax highlighting
- **Proposal System**: Review and accept/reject AI-generated changes
- **Diff View**: See exactly what changed before accepting
- **Session Management**: Save and load work sessions

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     React Frontend (Vite)                    │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │ Monaco Editor│  │ Chat Interface│  │ Session Mgmt │      │
│  └──────────────┘  └──────────────┘  └──────────────┘      │
└────────────────────────┬────────────────────────────────────┘
                         │ HTTP/REST
┌────────────────────────┴────────────────────────────────────┐
│                   Node.js API Server                         │
│  ┌──────────────────────────────────────────────────────┐   │
│  │              FastAPI Python Bridge                    │   │
│  └────────────────────┬─────────────────────────────────┘   │
└───────────────────────┴─────────────────────────────────────┘
                        │
┌───────────────────────┴─────────────────────────────────────┐
│                   ODCS Agent (Strands)                       │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │ RAG System   │  │ Validation   │  │ Templates    │      │
│  │ (FAISS)      │  │ (Pydantic)   │  │ (YAML)       │      │
│  └──────────────┘  └──────────────┘  └──────────────┘      │
└────────────────────────┬────────────────────────────────────┘
                         │
┌────────────────────────┴────────────────────────────────────┐
│                    AWS Bedrock                               │
│  ┌──────────────────────────────────────────────────────┐   │
│  │  Claude Sonnet 4.5  │  Titan Embeddings v2          │   │
│  └──────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
```

### Technology Stack

**Backend:**
- Python 3.11+ with Strands Agents framework
- FastAPI for Python bridge
- AWS Bedrock (Claude Sonnet 4.5, Titan Embeddings)
- FAISS for vector search
- Pydantic for validation

**Frontend:**
- React 18 with TypeScript
- Vite for build tooling
- Monaco Editor for code editing
- TailwindCSS for styling

**Infrastructure:**
- Node.js API server (Express)
- AWS SSO for authentication
- Local development with hot reload

## 🚀 Quick Start

### Prerequisites

- **Python 3.11+** with `uv` package manager
- **Node.js 18+** with `pnpm`
- **AWS Account** with Bedrock access
- **AWS CLI** configured with SSO

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/your-org/odcs-agent.git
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

4. **Configure AWS credentials**
   ```powershell
   .\make.ps1 aws-login
   ```

5. **Start the application**
   ```powershell
   .\make.ps1 server
   ```

6. **Open in browser**
   ```
   http://localhost:5173
   ```

### First Contract

Try these commands in the chat:
- English: "Generate a simple ODCS contract"
- Spanish: "Genera un contrato ODCS simple"
- French: "Générer un contrat ODCS simple"

The agent will generate a valid contract and propose it for review.

## 📖 Documentation

### Core Documentation
- **[Architecture Guide](docs/ARCHITECTURE.md)** - System design and components
- **[Setup Guide](docs/SETUP.md)** - Detailed installation and configuration
- **[Contributing Guide](CONTRIBUTING.md)** - How to contribute to the project

### Technical Documentation
- **[Agent Architecture](docs/design/agent-streaming-architecture.md)** - Strands agent implementation
- **[RAG System](docs/design/rag-system-architecture.md)** - Knowledge base and retrieval
- **[Validation Strategy](docs/design/validation-strategy.md)** - Pydantic validation approach

### User Guides
- **[Configuration Guide](docs/guides/configuration.md)** - Environment and settings
- **[Agent Proposal Flow](docs/guides/agent-proposal-flow.md)** - How proposals work

### Development
- **[Make System](docs/development/make-system.md)** - Build commands and automation
- **[SSL Certificate Setup](docs/development/quick-ssl-fix.md)** - Corporate network configuration

## � Project Structure

```
odcs-agent/
├── apps/
│   ├── api/              # Node.js API server
│   │   ├── src/          # API routes and services
│   │   └── python_bridge.py  # FastAPI bridge to Python
│   └── web/              # React frontend
│       └── src/          # React components and pages
├── backend/
│   ├── agent/            # Strands agent implementation
│   ├── models/           # Pydantic ODCS models
│   ├── rag/              # RAG system (FAISS, embeddings)
│   ├── storage/          # Storage abstractions
│   ├── templates/        # ODCS templates
│   └── tests/            # Test suite
├── data/
│   └── knowledge_base/   # ODCS documentation (23 docs)
│       ├── schemas/      # Pydantic schema reference
│       ├── examples/     # Minimal valid contracts
│       ├── documentation/# Section guides
│       └── best_practices/  # Validation troubleshooting
├── docs/                 # Project documentation
├── infrastructure/       # Terraform modules (future)
└── scripts/              # Build and utility scripts
```

## 🛠️ Development

### Available Commands

```powershell
# Development
.\make.ps1 server         # Start full stack
.\make.ps1 web-dev        # Frontend only
.\make.ps1 api-dev        # API only
.\make.ps1 python-bridge  # Python bridge only

# Testing
.\make.ps1 test           # Run all tests
.\make.ps1 test-unit      # Unit tests only
.\make.ps1 test-coverage  # With coverage report

# Code Quality
.\make.ps1 format         # Format Python code
.\make.ps1 lint           # Check code quality
.\make.ps1 web-check      # Check frontend code

# Knowledge Base
.\make.ps1 reingest-kb    # Rebuild FAISS index

# AWS
.\make.ps1 aws-check      # Verify AWS setup
.\make.ps1 aws-login      # Login to AWS SSO
```

### Running Tests

```powershell
# All tests
.\make.ps1 test

# Specific test types
.\make.ps1 test-unit
.\make.ps1 test-integration

# With coverage
.\make.ps1 test-coverage
```

### Code Style

- **Python**: PEP 8, 88-char limit, type hints required
- **TypeScript**: ESLint + Prettier
- **Commits**: Conventional Commits format

## 🤝 Contributing

We welcome contributions! Please see [CONTRIBUTING.md](CONTRIBUTING.md) for:
- Code of Conduct
- Development workflow
- Pull request process
- Coding standards

### Quick Contribution Guide

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Make your changes
4. Run tests (`.\make.ps1 test`)
5. Commit using conventional commits (`git commit -m "feat: add amazing feature"`)
6. Push to your fork (`git push origin feature/amazing-feature`)
7. Open a Pull Request

## 📊 Project Status

**Current Version**: 0.1.0 (Proof of Concept)

**Completed:**
- ✅ Agent with Strands framework
- ✅ RAG system with FAISS
- ✅ Pydantic validation
- ✅ Interactive IDE
- ✅ Multi-language support
- ✅ Knowledge base (23 documents)

**In Progress:**
- 🚧 Automated testing suite
- 🚧 Terraform deployment
- 🚧 CI/CD pipeline

**Planned:**
- 📋 Schema versioning
- 📋 Template marketplace
- 📋 Collaborative editing
- 📋 Contract diff/merge tools

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- [Strands Agents](https://github.com/strands-ai/strands-agents) - Agent framework
- [ODCS](https://github.com/bitol-io/open-data-contract-standard) - Data contract standard
- [AWS Bedrock](https://aws.amazon.com/bedrock/) - AI model hosting
- [FAISS](https://github.com/facebookresearch/faiss) - Vector search

## 📧 Contact

For questions or support, please open an issue on GitHub.

---

**Built with ❤️ for the data engineering community**
