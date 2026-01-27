# ODCS Agent Implementation

This module implements the ODCS Agent using the Strands Agents framework with Amazon Bedrock integration. The agent provides intelligent guidance for creating ODCS (Open Data Contract Standard) DataContracts with real-time validation, contextual assistance, and error handling.

## 🚀 Features

### Core Capabilities
- **Strands Agent Integration**: Built on Strands Agents framework with Bedrock LLM support
- **Real-time Validation**: Pydantic-based validation with detailed error reporting
- **Contextual Help**: Field-specific guidance and documentation
- **Template Management**: Pre-built templates with fallback mechanisms
- **Error Handling**: Graceful degradation when dependencies are unavailable
- **Conversation Context**: Maintains state across multi-turn conversations

### ODCS-Specific Tools
- **DataContract Validation**: Comprehensive validation using Pydantic models
- **Documentation Search**: RAG-powered search with fallback documentation
- **Template Loading**: Industry-specific templates with customization
- **Field Suggestions**: Context-aware value suggestions
- **Section Analysis**: Completeness scoring and improvement recommendations

## 📁 Module Structure

```
src/odcs_agent/agent/
├── __init__.py          # Module exports
├── odcs_agent.py        # Main ODCSAgent class
├── tools.py             # ODCS-specific Strands tools
├── factory.py           # Agent factory and dependency injection
└── README.md            # This documentation
```

## 🛠️ Quick Start

### Basic Usage

```python
from odcs_agent.agent import create_minimal_agent
from odcs_agent.models import ODCSSection

# Create agent with minimal configuration
agent = create_minimal_agent()

# Validate a DataContract section
metadata = {
    "api_version": "1.0.0",
    "kind": "DataContract",
    "id": "customer-data-v1",
    "version": "1.0.0",
    "status": "draft",
    "owner": "data-team",
    "contact": "data@company.com"
}

result = agent.validate_section(ODCSSection.METADATA, metadata)
print(f"Valid: {result.is_valid}")

# Get contextual help
help_text = agent.get_contextual_help("metadata", "api_version")
print(help_text)

# Process user input (requires Bedrock configuration)
response = agent.process_user_input("Help me create a metadata section")
print(response.message)
```

### Advanced Usage with Full Configuration

```python
from odcs_agent.agent import AgentFactory
from odcs_agent.config import Config

# Create configuration
config = Config.from_env()

# Create agent with all features
agent = AgentFactory.create_agent_with_fallbacks(
    config=config,
    enable_rag=True,
    enable_templates=True
)

# Use agent tools directly
from odcs_agent.agent.tools import ODCSTools

tools = ODCSTools(
    validator=agent.validator,
    rag_system=agent.rag_system,
    template_system=agent.template_system
)

# Analyze a section
analysis = tools.analyze_section(metadata, "metadata")
print(f"Completeness: {analysis['completeness_score']}")
print(f"Recommendations: {analysis['recommendations']}")
```

## ⚙️ Configuration

### Environment Variables

```bash
# LLM Configuration
ODCS_LLM_PROVIDER=bedrock
ODCS_LLM_MODEL_ID=anthropic.claude-4-sonnet-20250514-v1:0
ODCS_LLM_TEMPERATURE=0.3
ODCS_LLM_MAX_TOKENS=4096
AWS_REGION=us-east-1

# Agent Features
ODCS_ENVIRONMENT=local
DEBUG=false

# Optional: Bedrock credentials (if not using IAM roles)
AWS_ACCESS_KEY_ID=your_access_key
AWS_SECRET_ACCESS_KEY=your_secret_key
```

### Configuration Object

```python
from odcs_agent.config import Config, Environment

config = Config(
    environment=Environment.LOCAL,
    llm=LLMConfig(
        provider="bedrock",
        model_id="anthropic.claude-4-sonnet-20250514-v1:0",
        temperature=0.3,
        max_tokens=4096,
        region="us-east-1"
    ),
    debug=True
)
```

## 🔧 Tools Reference

### Validation Tool

```python
# Validate complete DataContract
result = tools.validate_datacontract({
    "metadata": {...},
    "scheduling": {...},
    "technical_ingestion": {...},
    "functional_ingestion": {...}
})

# Returns:
{
    "is_valid": bool,
    "errors": [{"field": str, "message": str, ...}],
    "warnings": [str],
    "suggestions": [str]
}
```

### Documentation Search Tool

```python
# Search ODCS documentation
results = tools.search_odcs_documentation(
    query="metadata fields",
    section="metadata",  # optional
    max_results=5
)

# Returns:
[{
    "content": str,
    "relevance_score": float,
    "source": str,
    "section": str
}]
```

### Template Tool

```python
# Load template
template = tools.load_template("finance")

# Returns:
{
    "id": str,
    "name": str,
    "description": str,
    "category": str,
    "industry": str,
    "template_data": dict,
    "created_by": str,
    "created_at": str
}
```

### Field Suggestions Tool

```python
# Get field suggestions
suggestions = tools.suggest_field_values(
    section="metadata",
    field="status",
    context={"industry": "finance"}  # optional
)

# Returns: ["draft", "active", "deprecated"]
```

### Section Analysis Tool

```python
# Analyze section completeness
analysis = tools.analyze_section(section_data, "metadata")

# Returns:
{
    "completeness_score": float,
    "recommendations": [str],
    "best_practices": [str],
    "potential_issues": [str],
    "validation_status": {"is_valid": bool, "errors": [str]}
}
```

### Field Help Tool

```python
# Get detailed field help
help_info = tools.get_field_help("metadata", "api_version")

# Returns:
{
    "description": str,
    "examples": [str],
    "validation_rules": [str],
    "common_values": [str],
    "related_fields": [str]
}
```

## 🛡️ Error Handling

The agent implements comprehensive error handling and fallback mechanisms:

### Graceful Degradation
- **Missing RAG System**: Falls back to static documentation
- **Missing Template System**: Uses built-in templates
- **LLM Unavailable**: Provides basic validation and help
- **Invalid Configuration**: Uses sensible defaults

### Error Recovery
```python
try:
    response = agent.process_user_input("user input")
except Exception as e:
    # Agent automatically provides fallback response
    response = agent._get_fallback_response(str(e))
```

### Validation Error Handling
```python
# Detailed validation errors with suggestions
result = agent.validate_section(ODCSSection.METADATA, invalid_data)

if not result.is_valid:
    for error in result.errors:
        print(f"Field: {error.field}")
        print(f"Message: {error.message}")
        print(f"Expected: {error.expected_type}")
        print(f"Current: {error.current_value}")
```

## 🧪 Testing

### Running Tests

```bash
# Run all agent tests
python -m pytest tests/unit/test_agent.py -v

# Run specific test class
python -m pytest tests/unit/test_agent.py::TestODCSAgent -v

# Run with coverage
python -m pytest tests/unit/test_agent.py --cov=src/odcs_agent/agent
```

### Demo Scripts

```bash
# Basic functionality demo
python examples/agent_demo.py

# Error handling demo
python examples/error_handling_demo.py
```

## 🔄 Integration Points

### Streamlit Interface
```python
# In Streamlit app
from odcs_agent.agent import create_odcs_agent

@st.cache_resource
def get_agent():
    return create_odcs_agent()

agent = get_agent()

# Use in Streamlit components
if st.button("Validate"):
    result = agent.validate_section(section, data)
    if result.is_valid:
        st.success("Validation passed!")
    else:
        for error in result.errors:
            st.error(f"{error.field}: {error.message}")
```

### RAG System Integration
```python
# Custom RAG system
class CustomRAGSystem:
    def search(self, query, section=None, k=5):
        # Implementation
        return [SearchResult(...)]

# Use with agent
agent = AgentFactory.create_agent(rag_system=CustomRAGSystem())
```

### Template System Integration
```python
# Custom template system
class CustomTemplateSystem:
    def load_template(self, template_id):
        # Implementation
        return Template(...)

# Use with agent
agent = AgentFactory.create_agent(template_system=CustomTemplateSystem())
```

## 📊 Performance Considerations

### Optimization Tips
- **Caching**: Use `@st.cache_resource` for agent instances in Streamlit
- **Lazy Loading**: RAG and template systems are loaded on-demand
- **Batch Validation**: Validate multiple sections together when possible
- **Context Management**: Limit conversation history to recent messages

### Resource Usage
- **Memory**: ~50MB base + model dependencies
- **CPU**: Minimal for validation, higher for LLM processing
- **Network**: Only for Bedrock API calls (when configured)

## 🚀 Deployment

### Local Development
```bash
# Set environment variables
export ODCS_ENVIRONMENT=local
export ODCS_LLM_PROVIDER=bedrock

# Run application
python -m streamlit run src/odcs_agent/interface/streamlit_app.py
```

### AWS Deployment
```bash
# Set production environment
export ODCS_ENVIRONMENT=aws
export AWS_REGION=us-east-1

# Use IAM roles for Bedrock access
# Deploy with ECS/Fargate
```

## 🔮 Future Enhancements

### Planned Features
- **Multi-language Support**: Support for multiple ODCS specification languages
- **Advanced RAG**: Vector database integration with semantic search
- **Template Generation**: AI-powered template creation from examples
- **Workflow Integration**: Integration with CI/CD pipelines
- **Collaborative Features**: Multi-user editing and review workflows

### Extension Points
- **Custom Validators**: Plugin system for domain-specific validation
- **External Tools**: Integration with external data catalogs
- **Notification System**: Alerts for validation failures and updates
- **Analytics**: Usage tracking and improvement suggestions

## 📚 References

- [Strands Agents Documentation](https://github.com/strands-agents/sdk-python)
- [Amazon Bedrock Documentation](https://docs.aws.amazon.com/bedrock/)
- [ODCS Specification](https://github.com/open-data-contract-standard)
- [Pydantic Documentation](https://docs.pydantic.dev/)

## 🤝 Contributing

1. Follow the existing code structure and patterns
2. Add comprehensive tests for new functionality
3. Update documentation for API changes
4. Ensure error handling and fallback mechanisms
5. Test with both local and AWS configurations

## 📄 License

This implementation is part of the ODCS Agent Guide project and follows the project's licensing terms.