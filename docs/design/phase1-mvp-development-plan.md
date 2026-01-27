# Phase 1 MVP Development Plan

## Overview

This document outlines the development path for Phase 1 MVP using our decomposed specs, focusing on local development with Strands Agent + Bedrock AgentCore integration.

## Phase 1 MVP Requirements

- **Local knowledge base** with ODCS documentation and examples
- **Generated documents** to guide the agent when building ODCS YAML
- **Streamlit UI** running locally for user interaction
- **Strands Agent** with Bedrock AgentCore for LLM orchestration

## Development Path

### **Step 1: Foundation Setup (Week 1)**

#### 1.1 Create MVP-focused spec updates
- Update `template-knowledge-system` spec for local knowledge base priority
- Update `odcs-agent-core` spec for Strands + AgentCore integration
- Create minimal `streamlit-interface` spec for Phase 1 UI

#### 1.2 Environment Setup
- Install Strands Agents SDK with Bedrock support
- Configure AWS Bedrock AgentCore access
- Set up local development environment

### **Step 2: Knowledge Base Foundation (Week 1-2)**

#### 2.1 Implement `template-knowledge-system` (Priority: HIGH)
**Focus**: Local knowledge base with generated ODCS documentation

**Key Components**:
- Local file-based knowledge storage
- ODCS documentation generator from Pydantic models
- Basic RAG system with local vector search (FAISS)
- Template management for ODCS examples

**Deliverables**:
- `src/odcs_agent/templates/` - Template management system
- `src/odcs_agent/rag/` - Local RAG implementation
- `data/knowledge_base/` - Generated ODCS documentation
- Generated YAML examples for different use cases

### **Step 3: Agent Core Implementation (Week 2-3)**

#### 3.1 Implement `odcs-agent-core` (Priority: HIGH)
**Focus**: Strands Agent with Bedrock AgentCore integration

**Key Components**:
- Strands Agent setup with Bedrock models
- AgentCore integration for deployment capability
- ODCS-specific tools for the agent
- Integration with knowledge base for contextual responses

**Deliverables**:
- `src/odcs_agent/agent/` - Strands Agent implementation
- Agent tools for ODCS validation and generation
- AgentCore configuration for local development
- Integration with template knowledge system

### **Step 4: Minimal Models (Week 2)**

#### 4.1 Implement core `odcs-models-validation` (Priority: MEDIUM)
**Focus**: Essential Pydantic models for ODCS validation

**Key Components**:
- Core ODCS Pydantic models (Contract_Metadata, Technical_Ingestion, Functional_Ingestion)
- Basic validation logic
- YAML/JSON serialization

**Deliverables**:
- `src/odcs_agent/models/` - Core Pydantic models
- Basic validation functionality
- Integration with agent for real-time validation

### **Step 5: Streamlit Interface (Week 3-4)**

#### 5.1 Implement minimal `streamlit-interface` (Priority: MEDIUM)
**Focus**: Basic UI for agent interaction and ODCS generation

**Key Components**:
- Simple chat interface with the agent
- ODCS form generation based on agent guidance
- YAML export functionality
- Basic progress tracking

**Deliverables**:
- `src/odcs_agent/interface/` - Streamlit application
- Agent chat integration
- ODCS form components
- Export functionality

### **Step 6: Integration & Testing (Week 4)**

#### 6.1 End-to-end integration
- Connect all components
- Test complete workflow: User → Streamlit → Agent → Knowledge Base → ODCS Generation
- Local deployment testing

## Technical Architecture for Phase 1

### **Component Integration**

```
Streamlit UI (Local)
    ↓
Strands Agent (Local + AgentCore)
    ↓
Knowledge Base (Local FAISS)
    ↓
ODCS Models (Pydantic)
    ↓
YAML Generation
```

### **Key Technologies**

- **Agent Framework**: Strands Agents SDK
- **LLM Provider**: AWS Bedrock (Claude/Anthropic models)
- **Deployment**: Bedrock AgentCore (with local development)
- **UI**: Streamlit (local development server)
- **Knowledge Base**: Local FAISS vector store
- **Validation**: Pydantic models
- **Storage**: Local file system

## Spec Updates Required

### **1. Update `template-knowledge-system` for Phase 1**

Add requirements for:
- Local FAISS vector store setup
- Automatic ODCS documentation generation
- Local file-based template storage
- Integration with Strands Agent tools

### **2. Update `odcs-agent-core` for Strands + AgentCore**

Add requirements for:
- Strands Agent SDK integration
- Bedrock AgentCore deployment configuration
- ODCS-specific agent tools
- Local development with AgentCore dev server

### **3. Simplify `streamlit-interface` for MVP**

Focus on:
- Basic agent chat interface
- Simple ODCS form generation
- YAML export functionality
- Minimal UI complexity for Phase 1

## Development Timeline

| Week | Focus | Deliverables |
|------|-------|-------------|
| 1 | Foundation + Knowledge Base | Local RAG system, generated docs |
| 2 | Agent Core + Models | Strands Agent, basic validation |
| 3 | Streamlit Interface | Basic UI, agent integration |
| 4 | Integration + Testing | End-to-end workflow, deployment |

## Success Criteria for Phase 1

- ✅ User can interact with agent through Streamlit UI
- ✅ Agent provides contextual ODCS guidance from knowledge base
- ✅ Agent generates valid ODCS YAML files
- ✅ System runs entirely locally with Bedrock AgentCore integration
- ✅ Knowledge base contains comprehensive ODCS documentation and examples

## Next Steps

1. **Update specs** with Phase 1 focus
2. **Set up development environment** with Strands + AgentCore
3. **Begin with knowledge base implementation** (highest priority)
4. **Implement agent core** with Strands integration
5. **Add minimal UI** for user interaction
6. **Test end-to-end workflow**

This approach leverages our decomposed specs while focusing on the essential components for Phase 1 MVP success.