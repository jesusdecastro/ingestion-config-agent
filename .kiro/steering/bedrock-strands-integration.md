---
inclusion: manual
keywords: ["bedrock", "strands", "agents", "llm"]
---

# Bedrock & Strands Agents Integration

## AWS Bedrock Configuration

### Model Selection
- **Primary**: Claude 3.5 Sonnet (anthropic.claude-3-5-sonnet-20241022-v2:0)
- **Fallback**: Claude 3 Haiku (anthropic.claude-3-haiku-20240307-v1:0)
- **Reasoning**: Balance of capability, speed, and cost for ODCS tasks

### Bedrock Client Setup
```python
import boto3
from strands_agents import BedrockLLM

bedrock_client = boto3.client('bedrock-runtime', region_name='us-east-1')
llm = BedrockLLM(
    client=bedrock_client,
    model_id="anthropic.claude-3-5-sonnet-20241022-v2:0",
    max_tokens=4096,
    temperature=0.1  # Low for consistent ODCS generation
)
```

## Strands Agents Framework

### Agent Architecture
```python
from strands_agents import Agent, Tool

class ODCSAgent(Agent):
    """AI agent for ODCS DataContract generation and validation."""
    
    def __init__(self, llm: BedrockLLM, tools: List[Tool]):
        super().__init__(
            llm=llm,
            tools=tools,
            system_prompt=self._get_system_prompt(),
            max_iterations=10
        )
```

### Tool Implementation Pattern
```python
from strands_agents import tool

@tool
def search_odcs_examples(query: str, section: str = None) -> Dict[str, Any]:
    """Search ODCS knowledge base for relevant examples."""
    pass

@tool
def validate_odcs_schema(schema_data: Dict[str, Any]) -> Dict[str, Any]:
    """Validate ODCS schema against specification."""
    pass
```

## Context Engineering Integration

### Token Management
- **Context Pruning**: Remove irrelevant RAG results before LLM calls
- **Streaming**: Use Bedrock streaming for long responses
- **Caching**: Cache frequent ODCS patterns and validations

### Error Handling
```python
class ResilientBedrockLLM(BedrockLLM):
    def generate(self, prompt: str) -> str:
        for attempt in range(self.max_retries):
            try:
                return super().generate(prompt)
            except ClientError as e:
                if e.response['Error']['Code'] == 'ThrottlingException':
                    time.sleep(self.backoff_factor ** attempt)
                    continue
                raise
```

## Tool Categories for ODCS

### 1. Knowledge Retrieval Tools
- `search_odcs_knowledge()` - Semantic search over knowledge base
- `get_field_examples()` - Find examples for specific ODCS fields
- `find_similar_schemas()` - Locate similar ODCS configurations
- `get_validation_rules()` - Retrieve validation constraints

### 2. Schema Manipulation Tools
- `validate_odcs_schema()` - Comprehensive schema validation
- `generate_odcs_section()` - Create ODCS sections from requirements
- `suggest_odcs_fields()` - Recommend fields based on context
- `fix_validation_errors()` - Auto-correct common ODCS issues

### 3. Template Management Tools
- `list_odcs_templates()` - Show available templates by category
- `apply_odcs_template()` - Apply template to current schema
- `create_custom_template()` - Generate reusable templates
- `merge_odcs_sections()` - Combine multiple ODCS parts

### 4. Export and Integration Tools
- `export_odcs_yaml()` - Generate final YAML output
- `export_odcs_json()` - Generate JSON format
- `validate_integration()` - Check compatibility with target systems
- `generate_documentation()` - Create human-readable docs

## Security Considerations

### IAM Permissions
```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": ["bedrock:InvokeModel", "bedrock:InvokeModelWithResponseStream"],
      "Resource": "arn:aws:bedrock:us-east-1::foundation-model/anthropic.claude-*"
    }
  ]
}
```

### Data Protection
- **No PII in Logs**: Sanitize ODCS content before logging
- **Encryption**: Use AWS KMS for sensitive ODCS templates
- **Access Control**: Role-based access to different ODCS template categories