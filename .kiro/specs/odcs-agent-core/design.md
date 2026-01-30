# ODCS Agent Core Design Document

## Overview

The ODCS Agent Core component implements the Strands Agents-based LLM orchestration and conversation logic for guiding users through ODCS DataContract creation. This component serves as the intelligent brain of the ODCS system, providing contextual guidance, validation, and adaptive assistance throughout the DataContract creation process.

## Architecture

### Core Components

```
src/odcs_agent/agent/
├── odcs_agent.py          # Main Strands Agent implementation
├── factory.py             # Agent factory and configuration
├── tools.py               # Specialized agent tools
└── context_manager.py     # Conversation context management
```

### Integration Points

- **Strands Framework**: Core LLM orchestration and agent lifecycle
- **RAG System**: Knowledge retrieval for contextual assistance
- **Models Layer**: ODCS schema validation and data structures
- **Storage Layer**: Persistent state and configuration management
- **Interface Layer**: User interaction and feedback mechanisms

## Design Decisions

### 1. Strands Agents Framework Integration

**Decision**: Use Strands Agents as the primary LLM orchestration framework.

**Rationale**: 
- Provides robust agent lifecycle management
- Built-in conversation context handling
- Extensible tool system for specialized ODCS operations
- Consistent with ecosystem standards

**Implementation**:
```python
class ODCSAgent(StrandsAgent):
    """Main ODCS agent implementing intelligent DataContract guidance."""
    
    def __init__(self, config: AgentConfig):
        super().__init__(config)
        self.context_manager = ConversationContextManager()
        self.tools = self._initialize_tools()
        
    def _initialize_tools(self) -> List[AgentTool]:
        return [
            ValidationTool(),
            SuggestionTool(),
            ExampleTool(),
            AnalysisTool(),
            ReviewTool(),
            ProposeChangesTool()
        ]
```

### 2. Adaptive Communication System

**Decision**: Implement experience-level adaptation with dynamic complexity adjustment.

**Rationale**:
- Users have varying technical backgrounds
- Learning progression requires gradual complexity increase
- Context-aware explanations improve user experience

**Implementation**:
```python
class CommunicationAdapter:
    """Adapts agent communication based on user experience level."""
    
    def __init__(self):
        self.experience_levels = {
            'beginner': BeginnerCommunicator(),
            'intermediate': IntermediateCommunicator(),
            'advanced': AdvancedCommunicator()
        }
    
    def adapt_response(self, response: str, user_level: str, context: dict) -> str:
        communicator = self.experience_levels[user_level]
        return communicator.format_response(response, context)
```

### 3. Context Management Strategy

**Decision**: Implement hierarchical context management with compression and summarization.

**Rationale**:
- Conversation context grows large over time
- Need to maintain coherence across sessions
- Balance between context richness and performance

**Implementation**:
```python
class ConversationContextManager:
    """Manages conversation context with intelligent compression."""
    
    def __init__(self, max_context_size: int = 10000):
        self.max_context_size = max_context_size
        self.context_layers = {
            'session': SessionContext(),
            'datacontract': DataContractContext(),
            'conversation': ConversationContext()
        }
    
    def compress_context(self) -> None:
        """Compress context when size limit is reached."""
        if self.get_context_size() > self.max_context_size:
            self._summarize_old_interactions()
            self._preserve_essential_context()
```

### 4. Specialized Agent Tools

**Decision**: Create domain-specific tools for ODCS operations.

**Rationale**:
- ODCS has specific validation rules and patterns
- Contextual suggestions require domain knowledge
- Modular tools enable focused functionality

**Tools Architecture**:
```python
class ValidationTool(AgentTool):
    """Real-time validation of ODCS DataContract fields."""
    
    async def execute(self, field_data: dict) -> ValidationResult:
        validator = ODCSValidator()
        return await validator.validate_field(field_data)

class SuggestionTool(AgentTool):
    """Provides contextual suggestions based on current configuration."""
    
    async def execute(self, context: dict) -> List[Suggestion]:
        suggester = ContextualSuggester()
        return await suggester.generate_suggestions(context)

class ExampleTool(AgentTool):
    """Retrieves relevant examples from knowledge base."""
    
    async def execute(self, query: str) -> List[Example]:
        rag_system = RAGSystem()
        return await rag_system.find_examples(query)

class ProposeChangesTool(AgentTool):
    """Proposes complete DataContract changes for user approval."""
    
    async def execute(self, new_content: str, reason: str) -> ProposalResult:
        """
        Propose changes to the DataContract for user review.
        
        This tool enables the agent to generate or modify complete DataContracts
        and present them to the user for approval through the IDE interface.
        
        Args:
            new_content: Complete YAML or JSON content of proposed contract
            reason: Clear explanation of changes and their benefits
            
        Returns:
            ProposalResult with status and instructions for user
            
        Workflow:
            1. Validate proposed content format (YAML/JSON)
            2. Set pending_approval in session_state
            3. Return success with user instructions
            4. UI displays approval banner with Accept/Reject buttons
            5. User accepts → content applied to editor
            6. User rejects → proposal dismissed, conversation continues
        """
        proposer = ChangeProposer(session_state)
        return await proposer.propose_changes(new_content, reason)
```

## Data Models

### Agent Configuration

```python
@dataclass
class AgentConfig:
    """Configuration for ODCS Agent initialization."""
    model_name: str
    temperature: float
    max_tokens: int
    experience_level: ExperienceLevel
    context_window_size: int
    tools_enabled: List[str]

@dataclass
class ConversationState:
    """Current state of user conversation."""
    session_id: str
    user_id: str
    datacontract_id: Optional[str]
    current_section: ODCSSection
    experience_level: ExperienceLevel
    context_history: List[Interaction]
    preferences: UserPreferences
```

### Response Models

```python
@dataclass
class AgentResponse:
    """Structured response from ODCS Agent."""
    message: str
    suggestions: List[Suggestion]
    validation_results: List[ValidationResult]
    examples: List[Example]
    next_steps: List[str]
    experience_adapted: bool

@dataclass
class Suggestion:
    """Contextual suggestion for user input."""
    field_name: str
    suggested_value: Any
    confidence: float
    rationale: str
    category: SuggestionCategory
```

## Correctness Properties

### Property 1: Strands Framework Integration Consistency
**Validates: Requirements 1.1, 1.2, 1.3, 1.4, 1.5**

For all agent interactions, the Strands framework SHALL:
- Load agent configuration correctly
- Process requests through configured LLM
- Generate responses following ODCS domain knowledge
- Handle LLM exceptions gracefully
- Maintain conversation context consistency

### Property 2: Guidance Completeness
**Validates: Requirements 2.1, 2.2, 2.3, 2.4, 2.5**

For all DataContract creation sessions, the agent SHALL:
- Guide through all five main sections (metadata, scheduling, technical ingestion, functional ingestion, data quality)
- Validate input for each section with contextual feedback
- Provide help with field descriptions and examples
- Explain technical terms with inline definitions
- Explain implications of configuration choices

### Property 3: Intelligent Assistance Accuracy
**Validates: Requirements 3.1, 3.2, 3.3, 3.4, 3.5**

For all user assistance requests, the agent SHALL:
- Provide real-time validation with specific error messages
- Suggest common values based on context and previous selections
- Offer guided assistance with step-by-step instructions
- Provide summary reviews with optimization recommendations
- Supply relevant examples based on current context

### Property 4: Analysis and Improvement Quality
**Validates: Requirements 4.1, 4.2, 4.3, 4.4, 4.5**

For all DataContract analysis operations, the agent SHALL:
- Analyze completed configurations and provide improvement suggestions
- Identify potential issues, missing optimizations, and compliance gaps
- Explain why each suggested change improves DataContract quality
- Highlight differences when comparing configurations
- Maintain version history with change explanations

### Property 5: Communication Adaptation Effectiveness
**Validates: Requirements 5.1, 5.2, 5.3, 5.4, 5.5**

For all user interactions, the agent SHALL:
- Offer appropriate experience levels with matching communication complexity
- Use simplified language and educational content in beginner mode
- Gradually introduce complex concepts with contextual explanations
- Adapt communication style based on demonstrated user understanding
- Provide multiple explanation levels from basic to technical

### Property 6: Context Management Coherence
**Validates: Requirements 6.1, 6.2, 6.3, 6.4, 6.5**

For all conversation management operations, the agent SHALL:
- Initialize conversation context with user preferences and DataContract state
- Restore conversation context and resume from last interaction point
- Maintain context about previous decisions and their relationships
- Reference previous conversation elements for coherent responses
- Summarize and compress context while preserving essential information

### Property 7: Error Handling Robustness
**Validates: Requirements 7.1, 7.2, 7.3, 7.4, 7.5**

For all error conditions, the agent SHALL:
- Provide fallback responses when LLM processing fails
- Explain issues clearly and guide toward valid input for invalid user input
- Prioritize essential functionality when system resources are limited
- Continue operating with reduced functionality when external dependencies fail
- Log detailed error information while providing user-friendly messages

### Property 8: Proposal Workflow Correctness
**Validates: Requirements 8.1, 8.2, 8.3, 8.4, 8.5, 8.6, 8.7**

For all DataContract proposal operations, the agent SHALL:
- Use propose_contract_changes tool when generating or modifying complete DataContracts
- Provide clear explanations of changes and their benefits
- Instruct users to review and accept proposed changes
- NOT propose additional changes while a proposal is pending approval
- Acknowledge user acceptance and continue assisting
- Acknowledge user rejection and ask how to improve the proposal
- Validate proposed content format (YAML/JSON) before submission

## Implementation Strategy

### Phase 1: Core Agent Framework
1. Implement basic Strands Agent integration
2. Create agent factory and configuration system
3. Implement basic conversation context management
4. Add error handling and fallback mechanisms

### Phase 2: Specialized Tools
1. Implement ValidationTool for real-time field validation
2. Create SuggestionTool for contextual recommendations
3. Add ExampleTool for knowledge base integration
4. Implement AnalysisTool for DataContract review

### Phase 3: Adaptive Communication
1. Create experience level detection and adaptation
2. Implement communication complexity adjustment
3. Add progressive learning support
4. Create multi-level explanation system

### Phase 4: Advanced Context Management
1. Implement context compression and summarization
2. Add cross-session context persistence
3. Create context relationship tracking
4. Implement intelligent context pruning

## Testing Strategy

### Property-Based Testing Framework
- **Framework**: Hypothesis for Python property-based testing
- **Test Categories**: Agent behavior, context management, communication adaptation
- **Coverage Target**: 100+ test iterations per property

### Unit Testing
- Individual tool functionality
- Context management operations
- Communication adaptation logic
- Error handling scenarios

### Integration Testing
- Strands framework integration
- RAG system interaction
- Storage layer communication
- Interface layer coordination

## Cross-Spec Integration

### Dependencies (Required by this spec)
- **odcs-models-validation**: Core ODCS data models, validation framework, and schema compliance
  - Uses: `ODCSValidator`, `ValidationResult`, `DataContract`, `MinimalDataContract`
  - Integration: ValidationTool connects to ODCSValidator for real-time field validation
- **template-knowledge-system**: RAG system, knowledge base, and content generation
  - Uses: `RAGSystem`, `SemanticSearchEngine`, `KnowledgeBase`, `TemplateManager`
  - Integration: ExampleTool retrieves contextual examples and documentation
- **storage-infrastructure**: Persistent state management and configuration storage
  - Uses: `StorageManager`, `LocalStorage`, `S3CloudStorage`
  - Integration: ConversationContextManager persists context across sessions

### Provides To (Specs that depend on this)
- **streamlit-interface**: Intelligent conversation management and ODCS guidance
  - Provides: `ODCSAgent`, `AgentResponse`, `ConversationContextManager`
  - Integration: Chat interface processes user messages through ODCSAgent
- **phase1-mvp-integration**: Core agent orchestration for MVP workflow
  - Provides: Strands Agent implementation with specialized ODCS tools
  - Integration: Central component in MVP integration architecture

### Integration Points
- **Validation Integration**: ValidationTool → odcs-models-validation.ODCSValidator
- **Knowledge Retrieval**: ExampleTool → template-knowledge-system.RAGSystem
- **Context Persistence**: ConversationContextManager → storage-infrastructure.StorageManager
- **UI Integration**: ODCSAgent → streamlit-interface chat components
- **MVP Orchestration**: Agent tools → phase1-mvp-integration workflow

## Dependencies

### External Dependencies
- `strands-agents`: Core agent framework and tool system
- `pydantic`: Data validation and serialization
- `asyncio`: Asynchronous operation support
- `logging`: Structured logging and error tracking
- `boto3`: AWS Bedrock integration for LLM services

## Configuration

### Environment Variables
```python
ODCS_AGENT_MODEL_NAME = "claude-3-sonnet"
ODCS_AGENT_TEMPERATURE = 0.7
ODCS_AGENT_MAX_TOKENS = 4000
ODCS_AGENT_CONTEXT_WINDOW = 10000
ODCS_AGENT_LOG_LEVEL = "INFO"
```

### Agent Configuration
```python
agent_config = AgentConfig(
    model_name=os.getenv("ODCS_AGENT_MODEL_NAME"),
    temperature=float(os.getenv("ODCS_AGENT_TEMPERATURE")),
    max_tokens=int(os.getenv("ODCS_AGENT_MAX_TOKENS")),
    experience_level=ExperienceLevel.INTERMEDIATE,
    context_window_size=int(os.getenv("ODCS_AGENT_CONTEXT_WINDOW")),
    tools_enabled=["validation", "suggestion", "example", "analysis"]
)
```

## Security Considerations

### Data Protection
- No sensitive data in conversation logs
- Encrypted context storage for persistent sessions
- User preference data anonymization

### Input Validation
- All user inputs validated before processing
- LLM response sanitization
- Context injection prevention

### Error Information
- Detailed errors logged securely
- User-facing errors sanitized
- No system internals exposed to users

## Performance Considerations

### Context Management
- Lazy loading of conversation history
- Intelligent context compression
- Background context summarization

### LLM Optimization
- Response caching for common queries
- Batch processing for multiple validations
- Streaming responses for long interactions

### Resource Management
- Connection pooling for external services
- Memory-efficient context storage
- Graceful degradation under load