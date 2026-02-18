# ODCS Agent Architecture

> **⚠️ Proof of Concept**: This architecture document describes a POC system. The implementation is functional but not production-ready. Expect incomplete error handling, limited testing, and areas requiring refactoring before production use.

**Version**: 0.1.0  
**Last Updated**: 2026-02-18  
**Status**: Proof of Concept

## 📋 Table of Contents

- [Overview](#overview)
- [System Architecture](#system-architecture)
- [Component Details](#component-details)
- [Data Flow](#data-flow)
- [Technology Stack](#technology-stack)
- [Design Decisions](#design-decisions)
- [Future Enhancements](#future-enhancements)

## 🎯 Overview

ODCS Agent is an AI-powered assistant for generating and validating ODCS (Open Data Contract Standard) DataContracts. The system combines:

- **Strands Agents Framework**: For LLM orchestration and tool usage
- **AWS Bedrock**: Claude Sonnet 4.5 for generation, Titan for embeddings
- **RAG System**: FAISS vector store with 23 ODCS documents
- **Pydantic Validation**: Strict schema validation against ODCS v1.0.0
- **Interactive IDE**: React-based editor with proposal system

### Key Capabilities

1. **Intelligent Generation**: Context-aware contract creation using RAG
2. **Real-time Validation**: Immediate feedback on contract correctness
3. **Multi-language Support**: English, Spanish, and French responses
4. **Streaming Responses**: Progressive output as agent generates content
5. **Session Management**: Save and resume work sessions

## 🏗️ System Architecture

### High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        User Browser                              │
│  ┌────────────────────────────────────────────────────────┐     │
│  │              React Frontend (Port 5173)                 │     │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐ │     │
│  │  │ Monaco Editor│  │ Chat Interface│  │ Session Mgmt │ │     │
│  │  └──────────────┘  └──────────────┘  └──────────────┘ │     │
│  └────────────────────────┬───────────────────────────────┘     │
└───────────────────────────┼─────────────────────────────────────┘
                            │ HTTP/REST
┌───────────────────────────┼─────────────────────────────────────┐
│                           │  Node.js API (Port 3000)             │
│  ┌────────────────────────┴───────────────────────────────┐     │
│  │                   Express Server                        │     │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐ │     │
│  │  │ Chat Routes  │  │ Session API  │  │ Template API │ │     │
│  │  └──────────────┘  └──────────────┘  └──────────────┘ │     │
│  └────────────────────────┬───────────────────────────────┘     │
└───────────────────────────┼─────────────────────────────────────┘
                            │ HTTP (Port 8000)
┌───────────────────────────┼─────────────────────────────────────┐
│                           │  Python Bridge (FastAPI)             │
│  ┌────────────────────────┴───────────────────────────────┐     │
│  │                   FastAPI Server                        │     │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐ │     │
│  │  │ Chat Endpoint│  │ Validation   │  │ Knowledge    │ │     │
│  │  └──────────────┘  └──────────────┘  └──────────────┘ │     │
│  └────────────────────────┬───────────────────────────────┘     │
└───────────────────────────┼─────────────────────────────────────┘
                            │
┌───────────────────────────┼─────────────────────────────────────┐
│                           │  ODCS Agent Core                     │
│  ┌────────────────────────┴───────────────────────────────┐     │
│  │              Strands Agent (ODCSAgent)                  │     │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐ │     │
│  │  │ RAG System   │  │ Validation   │  │ Templates    │ │     │
│  │  │ (FAISS)      │  │ (Pydantic)   │  │ (YAML)       │ │     │
│  │  └──────────────┘  └──────────────┘  └──────────────┘ │     │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐ │     │
│  │  │ Context Mgmt │  │ Tool Registry│  │ Response Gen │ │     │
│  │  └──────────────┘  └──────────────┘  └──────────────┘ │     │
│  └────────────────────────┬───────────────────────────────┘     │
└───────────────────────────┼─────────────────────────────────────┘
                            │
┌───────────────────────────┼─────────────────────────────────────┐
│                           │  AWS Bedrock                         │
│  ┌────────────────────────┴───────────────────────────────┐     │
│  │  ┌──────────────────────────────────────────────────┐  │     │
│  │  │  Claude Sonnet 4.5 (us.anthropic.claude-sonnet-4)│  │     │
│  │  │  - Contract generation                            │  │     │
│  │  │  - Conversation handling                          │  │     │
│  │  │  - Decision making                                │  │     │
│  │  └──────────────────────────────────────────────────┘  │     │
│  │  ┌──────────────────────────────────────────────────┐  │     │
│  │  │  Titan Embeddings v2 (amazon.titan-embed-text-v2)│  │     │
│  │  │  - Document embeddings (1024 dimensions)         │  │     │
│  │  │  - Query embeddings                               │  │     │
│  │  └──────────────────────────────────────────────────┘  │     │
│  └─────────────────────────────────────────────────────────┘     │
└─────────────────────────────────────────────────────────────────┘
```

For detailed component information, data flows, technology stack, and design decisions, see the full architecture document.

## 📚 Related Documentation

- [Agent Streaming Architecture](design/agent-streaming-architecture.md)
- [RAG System Architecture](design/rag-system-architecture.md)
- [Validation Strategy](design/validation-strategy.md)
- [Setup Guide](SETUP.md)
- [Contributing Guide](../CONTRIBUTING.md)

---

**Last Updated**: 2026-02-18  
**Maintainers**: ODCS Agent Team
