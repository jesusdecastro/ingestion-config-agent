"""
ODCS Agent implementation using Strands Agents framework.

This module implements the LLM-powered agent that guides users through
ODCS DataContract creation with contextual assistance and validation.
"""

import json
import logging
from typing import Any, Dict, List, Optional, Union

from strands import Agent, tool
from strands.models import BedrockModel

from backend.config import AppConfig
from backend.models import (
    AgentResponse,
    DataContractValidator,
    ODCSSection,
    SearchResult,
    Template,
    ValidationError,
    ValidationResult,
)
from backend.models.agent_models import ODCSProposal

logger = logging.getLogger(__name__)


class ODCSAgent:
    """
    ODCS Agent powered by Strands Agents framework.

    Provides intelligent guidance for creating ODCS DataContracts with:
    - Real-time validation using Pydantic models
    - Contextual help through RAG system
    - Template management and suggestions
    - Error handling and fallback mechanisms
    """

    def __init__(
        self,
        validator: Optional[DataContractValidator] = None,
        rag_system: Optional[Any] = None,
        template_system: Optional[Any] = None,
        config: Optional[AppConfig] = None,
    ):
        """
        Initialize ODCS Agent.

        Args:
            validator: Pydantic validator for DataContract validation
            rag_system: RAG system for knowledge retrieval
            template_system: Template management system
            config: Configuration object (creates default if None)
        """
        self.config = config if config is not None else AppConfig()
        self.validator = validator
        self.rag_system = rag_system
        self.template_system = template_system

        # Initialize Strands Agent
        self._initialize_agent()

        # Conversation context
        self.conversation_history: List[Dict[str, Any]] = []
        self.current_section: Optional[ODCSSection] = None
        self.current_datacontract: Dict[str, Any] = {}

        # Editor modification tracking
        self._modified_content: Optional[str] = None
        self._modification_reason: Optional[str] = None

    def _initialize_agent(self) -> None:
        """Initialize the Strands Agent with Bedrock model and tools."""
        try:
            # Initialize Bedrock model with inference profile for Claude 4.5
            # Use inference profile instead of direct model ID for newer Claude models
            inference_profile_id = self.config.llm.model_id

            # Prepare Bedrock model kwargs (no aws_profile - handled by boto3 session)
            bedrock_kwargs = {
                "model_id": inference_profile_id,
                "temperature": self.config.llm.temperature,
                "max_tokens": self.config.llm.max_tokens,
            }

            model = BedrockModel(**bedrock_kwargs)

            # Create agent with ODCS-specific tools (WITHOUT update_editor_content_tool)
            self.agent = Agent(
                model=model,
                tools=[
                    self._validate_datacontract_tool,
                    # REMOVED: self._update_editor_content_tool - using structured_output instead
                    self._search_odcs_documentation_tool,
                    self._load_template_tool,
                    self._suggest_field_values_tool,
                    self._analyze_section_tool,
                ],
                system_prompt=self._get_system_prompt(),
            )

            logger.info(
                "ODCS Agent initialized successfully with Bedrock model "
                f"(region: {self.config.aws.region})"
            )

        except Exception as e:
            logger.error(f"Failed to initialize ODCS Agent: {e}")
            raise RuntimeError(f"Agent initialization failed: {e}") from e

    def _get_system_prompt(self) -> str:
        """Get the system prompt optimized for ODCS guidance."""
        return self._get_system_prompt_with_language("en")

    def _get_system_prompt_with_language(self, language: str = "en") -> str:
        """Get the system prompt with language-specific instructions."""
        from .professional_prompts import get_professional_system_prompt

        return get_professional_system_prompt(language)

    def _detect_language(self, text: str) -> str:
        """Detect language from user input using heuristics."""
        text_lower = text.lower()

        # Spanish indicators
        spanish_indicators = [
            "qué",
            "cómo",
            "dónde",
            "cuándo",
            "por qué",
            "porqué",
            "hola",
            "gracias",
            "ayuda",
            "necesito",
            "quiero",
            "puedes",
            "podrías",
            "explica",
            "muestra",
        ]

        # French indicators
        french_indicators = [
            "qu'est",
            "comment",
            "où",
            "quand",
            "pourquoi",
            "bonjour",
            "merci",
            "aide",
            "besoin",
            "veux",
            "peux",
            "pourrais",
            "explique",
            "montre",
        ]

        # Count matches
        spanish_count = sum(
            1 for indicator in spanish_indicators if indicator in text_lower
        )
        french_count = sum(
            1 for indicator in french_indicators if indicator in text_lower
        )

        # Determine language
        if spanish_count > 0 and spanish_count >= french_count:
            return "es"
        elif french_count > 0:
            return "fr"
        else:
            return "en"

    def decide_action(
        self, user_message: str, context: Optional[Dict[str, Any]] = None
    ) -> "AgentActionDecision":
        """
        Decide what action to take based on user message.

        :param user_message: User's message
        :param context: Current editor context
        :returns: AgentActionDecision with reasoning
        """
        from backend.models.system_models import AgentActionDecision, AgentActionType

        # Build decision prompt
        has_context = bool(context and context.get("datacontract"))
        
        decision_prompt = f"""TASK: Classify this user request.

USER REQUEST: "{user_message}"

CLASSIFICATION OPTIONS:
1. generate_contract - User wants you to CREATE/GENERATE/MAKE a contract
2. conversational_response - User wants you to EXPLAIN/DISCUSS something

KEYWORDS FOR generate_contract:
genera, create, make, build, write, show, give, provide, add, update, modify, haz, pon, dame

KEYWORDS FOR conversational_response:  
qué es, what is, how does, explain, tell me about, describe

CURRENT REQUEST ANALYSIS:
Does it contain action words (genera, create, make, show)? → generate_contract
Does it only ask questions (qué, what, how, why)? → conversational_response

YOUR CLASSIFICATION:
action_type: [choose one]
reasoning: [one sentence why]"""

        try:
            # Use structured_output instead of invoke (Strands doesn't have invoke method)
            response = self.agent.structured_output(
                AgentActionDecision,
                decision_prompt,
            )
            
            logger.info(f"Agent decision: {response.action_type} - {response.reasoning}")
            return response
            
        except Exception as e:
            logger.error(f"Failed to get agent decision: {e}")
            # Default to conversational if decision fails
            return AgentActionDecision(
                action_type=AgentActionType.CONVERSATIONAL_RESPONSE,
                reasoning="Failed to analyze request, defaulting to conversation",
                requires_context=False
            )

    def generate_contract_structured(
        self, user_message: str, context: Optional[Dict[str, Any]] = None
    ) -> ODCSProposal:
        """
        Generate ODCS contract using structured output (no tools, no loops).

        :param user_message: User's request
        :param context: Current editor context
        :returns: ODCSProposal with validated content
        """
        import yaml

        # Build enhanced prompt with context
        current_content = ""
        if context and context.get("datacontract"):
            try:
                current_content = yaml.dump(
                    context["datacontract"], default_flow_style=False, sort_keys=False
                )
            except Exception as e:
                logger.warning("Failed to serialize context: %s", e)

        prompt = f"""Generate a complete ODCS DataContract based on this request.

USER REQUEST: {user_message}

CURRENT CONTENT:
{current_content if current_content else "None - creating new contract"}

═══════════════════════════════════════════════════════════════════════════════
CRITICAL: EXACT SCHEMA COMPLIANCE REQUIRED
═══════════════════════════════════════════════════════════════════════════════

You MUST follow the EXACT Pydantic schema below. Any deviation will cause validation errors.
DO NOT add extra fields. DO NOT use different field names. Follow this EXACTLY.

═══════════════════════════════════════════════════════════════════════════════
ODCS v1.0.0 PYDANTIC SCHEMA - FOLLOW EXACTLY
═══════════════════════════════════════════════════════════════════════════════

metadata:
  api_version: "1.0.0"                    # REQUIRED: string
  kind: "DataContract"                    # REQUIRED: string (exactly "DataContract")
  id: "unique-contract-id"                # REQUIRED: string (lowercase, hyphens ok)
  version: "1.0.0"                        # REQUIRED: string (semantic version)
  status: "active"                        # REQUIRED: string (active, draft, deprecated, retired)
  description: "Contract description"     # OPTIONAL: string
  tags:                                   # OPTIONAL: list of strings
    - "tag1"
    - "tag2"
  owner: "team-name"                      # REQUIRED: string
  contact: "team@company.com"             # REQUIRED: string (email)

scheduling:
  scheduler: "airflow"                    # REQUIRED: string (airflow, databricks, etc.)
  schedule:                               # REQUIRED: dict
    cron: "0 2 * * *"                     # Cron expression
    timezone: "UTC"                       # IANA timezone
  timeout: 7200                           # OPTIONAL: integer (seconds)
  dependencies:                           # OPTIONAL: dict
    in:
      - contract_id: "upstream-contract"
        condition: "success"
    out:
      - contract_id: "downstream-contract"
  execution_window:                       # OPTIONAL: dict
    start_time: "00:00"
    end_time: "06:00"
    timezone: "UTC"

technical_ingestion:
  environment:                            # REQUIRED: dict
    region: "us-east-1"
    vpc_id: "vpc-12345"
  source:                                 # REQUIRED: dict
    type: "sql-server"
    connection:
      host: "db.example.com"
      port: 1433
      database: "production"
      schema: "dbo"
  target:                                 # REQUIRED: dict
    type: "s3"
    bucket: "data-lake-raw"
    prefix: "data/"
    format: "parquet"

functional_ingestion:
  environment:                            # REQUIRED: dict
    execution_role: "arn:aws:iam::123:role/DataRole"
    temp_storage: "s3://temp-bucket/"
  ingestion:                              # REQUIRED: dict
    type: "snapshot"                      # snapshot, accumulation, consolidation, scd2
    mode: "full"                          # full, incremental
    accept_empty: false
  source:                                 # REQUIRED: dict
    file_pattern: "data_*.csv"
    location: "s3://source-bucket/"
    format: "csv"
  target:                                 # REQUIRED: dict
    table_name: "target_table"
    database: "analytics"
    schema: "public"
    write_mode: "overwrite"
  anonymization:                          # OPTIONAL: dict
    enabled: false

═══════════════════════════════════════════════════════════════════════════════
CRITICAL RULES
═══════════════════════════════════════════════════════════════════════════════

1. Return ONLY raw YAML - NO markdown code blocks (no ```)
2. Use EXACTLY the field names shown above - no variations
3. All REQUIRED fields MUST be present
4. Use proper YAML indentation (2 spaces per level)
5. Values must match expected types (string, integer, dict, list)

COMMON MISTAKES TO AVOID:
❌ scheduleCronExpression → ✅ Use schedule.cron
❌ source_type → ✅ Use source.type
❌ tables → ✅ Use target.table_name
❌ Extra fields not in schema → ✅ Only use fields shown above

═══════════════════════════════════════════════════════════════════════════════
RESPONSE FORMAT
═══════════════════════════════════════════════════════════════════════════════

Return a structured response with:
- content: Complete ODCS contract in raw YAML (no code blocks, no markdown)
- reason: Brief explanation of what you generated
- format: "yaml"

The contract will be validated against the Pydantic schema above.
"""

        # Use structured_output instead of tools - NO LOOPS
        logger.info("Generating contract with structured_output (no tools)")

        # structured_output signature: (output_model, prompt)
        result = self.agent.structured_output(ODCSProposal, prompt)

        # Validate the generated contract
        if result:
            proposal = result

            # Validate content is parseable YAML
            try:
                contract_data = yaml.safe_load(proposal.content)

                # Validate against ODCS schema (best effort)
                # Note: Validation may be strict - a "failed" validation doesn't mean
                # the contract is unusable, just that it may need minor adjustments
                validation_result = self._validate_datacontract_tool(contract_data)
                proposal.validation_passed = validation_result.get("is_valid", False)

                logger.info(
                    "Contract generated: %d chars, validation: %s",
                    len(proposal.content),
                    proposal.validation_passed,
                )

                if not proposal.validation_passed:
                    errors = validation_result.get("errors", [])
                    logger.info(
                        "Contract has %d validation notes (may be overly strict)",
                        len(errors),
                    )
                    # Log each error for debugging
                    for i, error in enumerate(errors[:5], 1):
                        logger.debug(
                            "Validation note %d: field=%s, message=%s",
                            i,
                            error.get("field", "unknown"),
                            error.get("message", "unknown"),
                        )
                else:
                    logger.info("Contract passed all validation checks")

            except yaml.YAMLError as e:
                logger.error("Generated content is not valid YAML: %s", e)
                proposal.validation_passed = False
            except Exception as e:
                logger.error("Validation failed: %s", e)
                proposal.validation_passed = False

            return proposal

        raise ValueError("Failed to generate structured output")

    @tool
    def _validate_datacontract_tool(
        self, contract_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Validates a DataContract against ODCS specification using Pydantic models.

        CRITICAL: Always use this tool before proposing any ODCS contract to the user.
        This ensures the contract is valid and follows all ODCS rules.

        Args:
            contract_data: Dictionary containing DataContract sections

        Returns:
            Dictionary with validation results, errors, and suggestions
        """
        try:
            if not self.validator:
                return {
                    "is_valid": False,
                    "error": "Validator not available",
                    "suggestions": ["Initialize validator before validation"],
                }

            # Validate using Pydantic models
            from ..models.validators import DataContractValidator as PydanticValidator

            try:
                # Create Pydantic validator instance
                pydantic_validator = PydanticValidator(**contract_data)

                # Perform full validation
                result = pydantic_validator.validate_full()

                return {
                    "is_valid": result.is_valid,
                    "errors": [
                        {
                            "field": error.field,
                            "message": error.message,
                            "expected_type": error.expected_type,
                            "current_value": str(error.current_value)[
                                :100
                            ],  # Limit length
                        }
                        for error in result.errors
                    ],
                    "warnings": [
                        {
                            "field": warning.field,
                            "message": warning.message,
                        }
                        for warning in result.warnings
                    ],
                    "suggestions": self._generate_validation_suggestions(result),
                    "validation_metadata": result.validation_metadata,
                }

            except Exception as pydantic_error:
                # Pydantic validation failed - extract detailed errors
                error_details = self._extract_pydantic_errors(pydantic_error)

                return {
                    "is_valid": False,
                    "errors": error_details,
                    "warnings": [],
                    "suggestions": [
                        "Fix the validation errors listed above",
                        "Ensure all required fields are present",
                        "Check that field types match the ODCS specification",
                    ],
                    "pydantic_error": str(pydantic_error)[:500],  # Include raw error
                }

        except Exception as e:
            logger.error("Validation error: %s", e)
            return {
                "is_valid": False,
                "error": str(e),
                "suggestions": ["Check data format and required fields"],
            }

    def _extract_pydantic_errors(self, error: Exception) -> list:
        """
        Extract detailed error information from Pydantic validation errors.

        :param error: Pydantic validation exception
        :returns: List of error dictionaries
        """
        from pydantic import ValidationError

        errors = []

        if isinstance(error, ValidationError):
            for err in error.errors():
                field_path = " -> ".join(str(loc) for loc in err["loc"])
                errors.append(
                    {
                        "field": field_path,
                        "message": err["msg"],
                        "error_type": err["type"],
                        "current_value": str(err.get("input", "N/A"))[:100],
                    }
                )
        else:
            errors.append(
                {
                    "field": "general",
                    "message": str(error),
                    "error_type": "unknown",
                    "current_value": "N/A",
                }
            )

        return errors

    # DEPRECATED: This tool is no longer used - we use structured_output instead
    # Kept for backward compatibility during transition
    # @tool
    # def _update_editor_content_tool(
    #     self, content: str, reason: str
    # ) -> Dict[str, Any]:
    #     """
    #     DEPRECATED: Use generate_contract_structured() instead.
    #     """
    #     logger.warning("_update_editor_content_tool called but is deprecated")
    #     return {
    #         "success": False,
    #         "error": "This tool is deprecated. Use structured_output instead.",
    #         "message": "Tool no longer available"
    #     }

    @tool
    def _search_odcs_documentation_tool(
        self, query: str, section: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Searches ODCS documentation and examples using RAG system.

        Args:
            query: Search query string
            section: Optional ODCS section to filter results

        Returns:
            List of relevant documentation snippets and examples
        """
        try:
            if not self.rag_system:
                # Fallback to basic documentation
                return self._get_fallback_documentation(query, section)

            # Use RAG system for search - correct method is query_knowledge_base
            rag_response = self.rag_system.query_knowledge_base(
                query=query,
                context={"section": section} if section else {},
                max_results=5,
                min_confidence=0.3
            )

            return [
                {
                    "content": doc.get("content", ""),
                    "relevance_score": doc.get("quality_score", 0.0),
                    "source": doc.get("source", ""),
                    "section": doc.get("category", ""),
                }
                for doc in rag_response.source_documents
            ]

        except Exception as e:
            logger.error(f"Documentation search error: {e}")
            return self._get_fallback_documentation(query, section)

    @tool
    def _load_template_tool(self, template_id: str) -> Dict[str, Any]:
        """
        Loads a predefined ODCS template by ID.

        Args:
            template_id: Unique identifier for the template

        Returns:
            Dictionary containing template data and metadata
        """
        try:
            if not self.template_system:
                return self._get_fallback_template(template_id)

            # Correct method is get_template
            template = self.template_system.get_template(template_id)

            return {
                "id": template.id,
                "name": template.name,
                "description": template.description,
                "category": template.category.model_dump() if hasattr(template.category, 'model_dump') else str(template.category),
                "content": template.content,
                "version": template.version,
                "created_by": template.created_by,
                "created_at": template.created_at.isoformat() if hasattr(template.created_at, 'isoformat') else str(template.created_at),
            }

        except Exception as e:
            logger.error(f"Template loading error: {e}")
            return self._get_fallback_template(template_id)

    @tool
    def _suggest_field_values_tool(
        self, section: str, field: str, context: Optional[Dict[str, Any]] = None
    ) -> List[str]:
        """
        Suggests appropriate values for a specific field based on context.

        Args:
            section: ODCS section name
            field: Field name within the section
            context: Optional context information

        Returns:
            List of suggested values
        """
        try:
            # Generate context-aware suggestions
            suggestions = self._generate_field_suggestions(
                section, field, context or {}
            )
            return suggestions

        except Exception as e:
            logger.error(f"Field suggestion error: {e}")
            return [f"Error generating suggestions: {e}"]

    @tool
    def _analyze_section_tool(
        self, section_data: Dict[str, Any], section_name: str
    ) -> Dict[str, Any]:
        """
        Analyzes a completed section for improvements and best practices.

        Args:
            section_data: Section data to analyze
            section_name: Name of the ODCS section

        Returns:
            Dictionary with analysis results and recommendations
        """
        try:
            analysis = {
                "completeness_score": self._calculate_completeness_score(
                    section_data, section_name
                ),
                "recommendations": self._generate_section_recommendations(
                    section_data, section_name
                ),
                "best_practices": self._get_section_best_practices(section_name),
                "potential_issues": self._identify_potential_issues(
                    section_data, section_name
                ),
            }

            return analysis

        except Exception as e:
            logger.error(f"Section analysis error: {e}")
            return {
                "error": str(e),
                "recommendations": ["Unable to analyze section at this time"],
            }

    def process_user_input(
        self, user_input: str, context: Optional[Dict[str, Any]] = None
    ) -> AgentResponse:
        """
        Process user input with enhanced UX and intelligent context management.

        Args:
            user_input: User's input message
            context: Optional context information

        Returns:
            AgentResponse with message, suggestions, and next steps
        """
        try:
            # Update conversation context with enhanced tracking
            self._update_enhanced_context(context or {})

            # Analyze user intent for better response routing
            user_intent = self._analyze_user_intent(user_input)

            # Add to conversation history with intent tracking
            self.conversation_history.append(
                {
                    "role": "user",
                    "content": user_input,
                    "timestamp": self._get_timestamp(),
                    "context": context,
                    "intent": user_intent,
                }
            )

            # Prepare enhanced context for agent
            agent_context = self._prepare_enhanced_agent_context(context, user_intent)

            # Route to specialized handlers for better responses
            if user_intent in ["validation_request", "error_help", "field_help"]:
                response = self._handle_specialized_request(
                    user_input, user_intent, agent_context
                )
            else:
                # Process with Strands Agent for general conversation
                # Use stream_async and collect the final result
                import asyncio
                import concurrent.futures

                async def get_response():
                    """Async wrapper to collect streaming response."""
                    full_response = ""
                    async for event in self.agent.stream_async(user_input, context=agent_context):
                        # Collect text chunks
                        if "data" in event:
                            full_response += event["data"]
                        # Get final result
                        if "result" in event:
                            return event["result"]
                    return full_response

                # FastAPI already has an event loop running, so we need to run
                # the async agent call in a separate thread to avoid conflicts
                with concurrent.futures.ThreadPoolExecutor() as executor:
                    future = executor.submit(asyncio.run, get_response())
                    response = future.result()

            # Parse agent response with enhanced UX
            agent_response = self._parse_agent_response(response)

            # Query RAG for source documents if available
            if self.rag_system and user_intent not in ["validation_request"]:
                try:
                    rag_response = self.rag_system.query_knowledge_base(
                        user_input,
                        context=agent_context,
                        max_results=3,
                        min_confidence=0.3
                    )
                    agent_response.source_documents = rag_response.source_documents
                except Exception as e:
                    logger.warning(f"Failed to get RAG source documents: {e}")

            # Add to conversation history with response metadata
            self.conversation_history.append(
                {
                    "role": "assistant",
                    "content": agent_response.message,
                    "timestamp": self._get_timestamp(),
                    "suggestions": agent_response.suggestions,
                    "intent_handled": user_intent,
                }
            )

            return agent_response

        except Exception as e:
            logger.error(f"Error processing user input: {e}")
            return self._get_empathetic_fallback_response(str(e))

    async def process_user_input_stream(
        self, user_input: str, context: Optional[Dict[str, Any]] = None
    ):
        """
        Process user input with streaming response.

        Args:
            user_input: User's input message
            context: Optional context information

        Yields:
            Stream events including text chunks, tool usage, and metadata
        """
        try:
            # Update conversation context
            self._update_enhanced_context(context or {})

            # Inject current editor content into system prompt
            self._inject_editor_context_into_prompt(context or {})

            # Detect language for multi-language support
            detected_language = self._detect_language(user_input)
            if detected_language != getattr(self, "_current_language", "en"):
                self._current_language = detected_language
                # Update system prompt with language
                self.agent.system_prompt = self._get_system_prompt_with_language(
                    detected_language
                )
                # Re-inject editor context after language change
                self._inject_editor_context_into_prompt(context or {})

            # Analyze user intent
            user_intent = self._analyze_user_intent(user_input)

            # Add to conversation history
            self.conversation_history.append(
                {
                    "role": "user",
                    "content": user_input,
                    "timestamp": self._get_timestamp(),
                    "context": context,
                    "intent": user_intent,
                    "language": detected_language,
                }
            )

            # Prepare context
            agent_context = self._prepare_enhanced_agent_context(context, user_intent)

            # Stream response from agent
            full_response = ""
            async for event in self.agent.stream_async(
                user_input, context=agent_context
            ):
                # Yield event to UI
                yield event

                # Collect full response
                if "data" in event:
                    full_response += event["data"]

            # Parse final response
            agent_response = self._parse_agent_response(full_response)

            # Add to conversation history
            self.conversation_history.append(
                {
                    "role": "assistant",
                    "content": agent_response.message,
                    "timestamp": self._get_timestamp(),
                    "suggestions": agent_response.suggestions,
                    "intent_handled": user_intent,
                    "language": detected_language,
                }
            )

            # Yield final metadata
            yield {
                "type": "complete",
                "response": agent_response,
                "modified_content": self._modified_content,
                "modification_reason": self._modification_reason,
            }

            # Reset modified content
            self._modified_content = None
            self._modification_reason = None

        except Exception as e:
            logger.error("Error in streaming: %s", e)
            yield {
                "type": "error",
                "error": str(e),
                "message": "An error occurred while processing your request.",
            }

    def _update_enhanced_context(self, context: Dict[str, Any]) -> None:
        """Update internal context state with enhanced tracking."""
        if "current_section" in context:
            self.current_section = context["current_section"]

        if "datacontract" in context:
            datacontract_data = context["datacontract"]
            # Validate that datacontract is a dictionary before updating
            if isinstance(datacontract_data, dict):
                self.current_datacontract.update(datacontract_data)
            else:
                logger.warning(
                    "Invalid datacontract format in context: %s",
                    type(datacontract_data).__name__,
                )

        # Track user experience level for personalized responses
        if "experience_level" in context:
            self._current_experience_level = context["experience_level"]

        # Track user progress for intelligent suggestions
        if "completed_sections" in context:
            self._completed_sections = context["completed_sections"]

    def _inject_editor_context_into_prompt(self, context: Dict[str, Any]) -> None:
        """
        Inject current editor content into system prompt.

        This ensures the agent can see and reference the current DataContract.
        """
        import yaml

        # Get current content
        datacontract = context.get("datacontract", {})
        content_format = context.get("format", "yaml")

        # Build editor context section
        if datacontract and isinstance(datacontract, dict):
            try:
                if content_format == "json":
                    import json

                    content_str = json.dumps(datacontract, indent=2)
                else:
                    content_str = yaml.dump(datacontract, default_flow_style=False)

                editor_context = f"""

CURRENT EDITOR CONTENT:
The user is currently working on the following DataContract in the IDE:

```{content_format}
{content_str}
```

When the user asks you to modify the contract, use the update_editor_content tool with the complete modified content.
Always preserve existing fields unless explicitly asked to remove them.
"""
            except Exception as e:
                logger.warning(f"Failed to serialize editor content: {e}")
                editor_context = "\n\nCURRENT EDITOR CONTENT: (empty or invalid)\n"
        else:
            editor_context = "\n\nCURRENT EDITOR CONTENT: (empty)\n"

        # Append to system prompt
        base_prompt = self._get_system_prompt_with_language(
            getattr(self, "_current_language", "en")
        )
        self.agent.system_prompt = base_prompt + editor_context

    def _analyze_user_intent(self, user_input: str) -> str:
        """Analyze user input to determine intent for better response routing."""
        user_input_lower = user_input.lower()

        # Validation and error-related intents
        if any(
            word in user_input_lower
            for word in ["validate", "check", "error", "wrong", "invalid"]
        ):
            return "validation_request"

        # Help and explanation intents
        if any(
            word in user_input_lower
            for word in ["help", "explain", "what is", "how do", "what does"]
        ):
            return "field_help"

        # Example and template intents
        if any(
            word in user_input_lower
            for word in ["example", "template", "sample", "show me"]
        ):
            return "example_request"

        # Suggestion and recommendation intents
        if any(
            word in user_input_lower
            for word in ["suggest", "recommend", "best practice", "should i"]
        ):
            return "suggestion_request"

        # Progress and next steps intents
        if any(
            word in user_input_lower
            for word in ["next", "what now", "done", "finished", "complete"]
        ):
            return "progress_inquiry"

        # General conversation
        return "general_conversation"

    def _prepare_enhanced_agent_context(
        self, context: Optional[Dict[str, Any]], user_intent: str
    ) -> Dict[str, Any]:
        """Prepare enhanced context for the agent with intent-aware information."""
        agent_context = {
            "current_section": self.current_section,
            "datacontract": self.current_datacontract,
            "conversation_history": self.conversation_history[-5:],  # Last 5 messages
            "user_intent": user_intent,
            "experience_level": getattr(
                self, "_current_experience_level", "intermediate"
            ),
            "completed_sections": getattr(self, "_completed_sections", []),
        }

        if context:
            agent_context.update(context)

        # Add intent-specific context
        if user_intent == "validation_request" and self.current_section:
            agent_context["validation_focus"] = self.current_section
        elif user_intent == "example_request":
            agent_context["example_needed"] = True
        elif user_intent == "progress_inquiry":
            agent_context["progress_summary"] = self._get_progress_summary()

        return agent_context

    def _handle_specialized_request(
        self, user_input: str, intent: str, context: Dict[str, Any]
    ) -> str:
        """Handle specialized requests with targeted responses."""
        try:
            if intent == "validation_request":
                return self._handle_validation_request_specialized(context)
            elif intent == "field_help":
                return self._handle_field_help_specialized(user_input, context)
            elif intent == "error_help":
                return self._handle_error_help_specialized(user_input, context)
            else:
                # Fall back to general agent processing
                import asyncio

                try:
                    loop = asyncio.get_event_loop()
                except RuntimeError:
                    loop = asyncio.new_event_loop()
                    asyncio.set_event_loop(loop)

                return loop.run_until_complete(
                    self.agent.invoke_async(user_input, context=context)
                )
        except Exception as e:
            logger.error("Error in specialized request handling: %s", e)
            intent_display = intent.replace("_", " ")
            return (
                f"I understand you need help with {intent_display}, but I'm "
                "having trouble processing that right now. Can you try "
                "rephrasing your request?"
            )

    def _handle_validation_request_specialized(self, context: Dict[str, Any]) -> str:
        """Handle validation requests with detailed, user-friendly feedback."""
        if not self.current_section or not context.get("section_data"):
            return "I'd be happy to validate your work! Which section would you like me to check? Please make sure you have some data entered first."

        try:
            # Perform validation using existing tools
            section_data = context.get("section_data", {})
            validation_result = self._validate_datacontract_tool(
                {self.current_section: section_data}
            )

            if validation_result.get("is_valid"):
                return f"🎉 Excellent! Your {self.current_section.replace('_', ' ').title()} section looks great and follows all ODCS requirements. You're ready to move on to the next section!"
            else:
                errors = validation_result.get("errors", [])
                error_details = []
                for error in errors[:3]:  # Limit to top 3 errors
                    field = error.get("field", "Unknown field")
                    message = error.get("message", "Unknown error")
                    error_details.append(f"• **{field}**: {message}")

                error_text = "\n".join(error_details)
                return f"🔍 I found a few things we can improve in your {self.current_section.replace('_', ' ').title()} section:\n\n{error_text}\n\n💡 Don't worry - these are easy to fix! Would you like me to help you address each one?"

        except Exception as e:
            return f"I'm having trouble validating your section right now. Can you tell me which specific field you're concerned about? I can provide guidance on that."

    def _handle_field_help_specialized(
        self, user_input: str, context: Dict[str, Any]
    ) -> str:
        """Handle field help requests with contextual, experience-appropriate explanations."""
        # Extract field name from user input
        field_keywords = [
            "id",
            "version",
            "owner",
            "contact",
            "scheduler",
            "frequency",
            "source",
            "target",
            "type",
            "mode",
        ]
        mentioned_field = None

        for keyword in field_keywords:
            if keyword in user_input.lower():
                mentioned_field = keyword
                break

        if mentioned_field and self.current_section:
            help_text = self.get_contextual_help(self.current_section, mentioned_field)
            experience_level = context.get("experience_level", "intermediate")

            if experience_level == "beginner":
                return f"📚 **Understanding the {mentioned_field.title()} field:**\n\n{help_text}\n\n🤝 Need more details or have questions about this? Just ask!"
            else:
                return f"ℹ️ **{mentioned_field.title()} field guidance:**\n\n{help_text}"

        return "I'd love to help explain any field! Which specific field are you curious about? You can ask things like 'What is the version field?' or 'How do I set the scheduler?'"

    def _handle_error_help_specialized(
        self, user_input: str, context: Dict[str, Any]
    ) -> str:
        """Handle error help requests with clear guidance."""
        return "I can help you fix errors! Please share the specific error message you're seeing, or let me validate your current configuration to identify any issues."

    def _get_progress_summary(self) -> Dict[str, Any]:
        """Get a summary of current progress for context."""
        total_sections = (
            4  # metadata, scheduling, technical_ingestion, functional_ingestion
        )
        completed = len(
            [
                k
                for k in self.current_datacontract.keys()
                if k
                in [
                    "metadata",
                    "scheduling",
                    "technical_ingestion",
                    "functional_ingestion",
                ]
            ]
        )

        return {
            "completed_sections": completed,
            "total_sections": total_sections,
            "progress_percentage": (completed / total_sections) * 100,
            "current_section": self.current_section,
            "sections_remaining": total_sections - completed,
        }

    def validate_section(
        self, section: ODCSSection, section_data: Dict[str, Any]
    ) -> ValidationResult:
        """
        Validate a specific ODCS section.

        Args:
            section: ODCS section type
            section_data: Section data to validate

        Returns:
            ValidationResult with validation status and errors
        """
        try:
            if not self.validator:
                return ValidationResult(
                    is_valid=False,
                    errors=[
                        ValidationError(
                            field="general", message="Validator not available"
                        )
                    ],
                )

            # Validate based on section type
            if section == ODCSSection.METADATA:
                from ..models.validators import ContractMetadataValidator

                ContractMetadataValidator(**section_data)
            elif section == ODCSSection.SCHEDULING:
                from ..models.validators import SchedulingValidator

                SchedulingValidator(**section_data)
            elif section == ODCSSection.TECHNICAL_INGESTION:
                from ..models.validators import TechnicalIngestionValidator

                TechnicalIngestionValidator(**section_data)
            elif section == ODCSSection.FUNCTIONAL_INGESTION:
                from ..models.validators import FunctionalIngestionValidator

                FunctionalIngestionValidator(**section_data)

            return ValidationResult(is_valid=True, errors=[], warnings=[])

        except Exception as e:
            logger.error(f"Section validation error: {e}")
            return ValidationResult(
                is_valid=False,
                errors=[ValidationError(field="general", message=str(e))],
            )

    def get_contextual_help(self, section: str, field: str) -> str:
        """
        Get contextual help for a specific field.

        Args:
            section: ODCS section name
            field: Field name

        Returns:
            Help text for the field
        """
        try:
            # Use RAG system if available
            if self.rag_system:
                query = f"{section} {field} field description examples"
                results = self.rag_system.search(query, section=section)
                if results:
                    return results[0].content

            # Fallback to static help
            return self._get_static_field_help(section, field)

        except Exception as e:
            logger.error(f"Error getting contextual help: {e}")
            return f"Help not available for {field} in {section}"

    def _update_context(self, context: Dict[str, Any]) -> None:
        """Update internal context state."""
        if "current_section" in context:
            self.current_section = context["current_section"]

        if "datacontract" in context:
            datacontract_data = context["datacontract"]
            # Validate that datacontract is a dictionary before updating
            if isinstance(datacontract_data, dict):
                self.current_datacontract.update(datacontract_data)
            else:
                logger.warning(
                    "Invalid datacontract format in context: %s",
                    type(datacontract_data).__name__,
                )

    def _parse_agent_response(self, response: Any) -> AgentResponse:
        """Parse Strands Agent response into AgentResponse model with enhanced UX."""
        try:
            # Extract message from response
            message = (
                str(response)
                if response
                else ("I'm here to help! What would you like to work on?")
            )

            # Enhance message with context-aware improvements
            message = self._enhance_response_message(message)

            # Generate intelligent suggestions based on current context
            suggestions = self._generate_intelligent_suggestions()

            # Generate contextual next steps
            next_steps = self._generate_contextual_next_steps()

            # Create response with modified content if available
            agent_response = AgentResponse(
                message=message,
                suggestions=suggestions,
                next_steps=next_steps,
            )

            # Attach modified content if tool was used
            if self._modified_content:
                agent_response.modified_content = self._modified_content
                agent_response.modification_reason = self._modification_reason
                # Reset for next interaction
                self._modified_content = None
                self._modification_reason = None

            return agent_response

        except Exception as e:
            logger.error("Error parsing agent response: %s", e)
            return self._get_empathetic_fallback_response(str(e))

    def _enhance_response_message(self, message: str) -> str:
        """Enhance the agent response message with better UX."""
        # Add context-aware enhancements
        if self.current_section:
            section_name = self.current_section.replace("_", " ").title()
            if "validation" in message.lower() and "error" in message.lower():
                message = f"🔍 **{section_name} Section Feedback**\n\n{message}\n\n💡 Don't worry - validation errors are normal and help ensure your DataContract is production-ready!"
            elif "complete" in message.lower() or "valid" in message.lower():
                message = f"🎉 **Great progress on {section_name}!**\n\n{message}"

        # Add encouraging language for beginners
        experience_level = getattr(self, "_current_experience_level", None)
        if experience_level == "beginner":
            if "error" in message.lower():
                message += "\n\n🤝 Remember, I'm here to help you through any challenges. Feel free to ask questions!"

        return message

    def _generate_intelligent_suggestions(self) -> List[str]:
        """Generate intelligent suggestions based on current context and user behavior."""
        suggestions = []

        # Context-aware suggestions based on current section
        if self.current_section:
            section_suggestions = self._get_section_specific_suggestions(
                self.current_section
            )
            suggestions.extend(section_suggestions)

        # Progress-based suggestions
        completed_sections = len(
            [k for k in self.current_datacontract.keys() if k != "metadata"]
        )
        if completed_sections == 0:
            suggestions.append(
                "🚀 Start with the Metadata section to define your contract basics"
            )
        elif completed_sections == 1:
            suggestions.append(
                "⏰ Configure Scheduling to define when your data pipeline runs"
            )
        elif completed_sections == 2:
            suggestions.append(
                "🔌 Set up Technical Ingestion to connect to your data sources"
            )

        # Experience-level appropriate suggestions
        experience_level = getattr(self, "_current_experience_level", "intermediate")
        if experience_level == "beginner":
            suggestions.extend(
                [
                    "💡 Ask me to explain any field you're unsure about",
                    "📋 Use 'show example' to see sample configurations",
                    "✅ Validate your work frequently to catch issues early",
                ]
            )
        elif experience_level == "advanced":
            suggestions.extend(
                [
                    "🔧 Review advanced configuration options for optimization",
                    "📊 Consider data quality rules and monitoring setup",
                    "🏗️ Explore custom transformation patterns",
                ]
            )

        # Conversation history-based suggestions
        recent_topics = self._analyze_recent_conversation_topics()
        if "error" in recent_topics:
            suggestions.append(
                "🛠️ Need help fixing validation errors? I can walk you through each one"
            )
        if "template" in recent_topics:
            suggestions.append(
                "📝 Want to customize the template for your specific use case?"
            )

        return suggestions[:4]  # Limit to top 4 most relevant

    def _generate_contextual_next_steps(self) -> List[str]:
        """Generate contextual next steps based on current progress and user behavior."""
        steps = []

        # Analyze current progress
        sections_completed = set(self.current_datacontract.keys())
        required_sections = {
            "metadata",
            "scheduling",
            "technical_ingestion",
            "functional_ingestion",
        }
        remaining_sections = required_sections - sections_completed

        if not self.current_datacontract:
            steps.extend(
                [
                    "🏁 Start by creating your contract metadata (ID, version, owner)",
                    "📚 Browse available templates to speed up configuration",
                    "❓ Ask me any questions about ODCS concepts",
                ]
            )
        elif "metadata" in sections_completed and len(remaining_sections) > 0:
            next_section = list(remaining_sections)[0].replace("_", " ").title()
            steps.extend(
                [
                    f"➡️ Continue with {next_section} configuration",
                    "🔍 Validate your current progress",
                    "💾 Save your work and test the configuration",
                ]
            )
        elif len(remaining_sections) == 0:
            steps.extend(
                [
                    "🎯 Review and validate your complete DataContract",
                    "🚀 Test your configuration in a development environment",
                    "📤 Export your DataContract for deployment",
                ]
            )
        else:
            steps.extend(
                [
                    "✨ Complete the current section you're working on",
                    "🔄 Review and refine your existing configurations",
                    "📋 Check out best practices for your use case",
                ]
            )

        return steps[:3]  # Limit to top 3 most actionable steps

    def _get_section_specific_suggestions(self, section: str) -> List[str]:
        """Get suggestions specific to the current section."""
        section_suggestions = {
            "metadata": [
                "📝 Use descriptive IDs that reflect your data product purpose",
                "🏷️ Add meaningful tags for better discoverability",
                "👥 Ensure contact information is actively monitored",
            ],
            "scheduling": [
                "⏰ Consider your data freshness requirements when setting frequency",
                "🔄 Add retry logic for production resilience",
                "⚡ Set appropriate timeouts to prevent hanging jobs",
            ],
            "technical_ingestion": [
                "🔐 Use secure connection methods and credential management",
                "📊 Test connectivity before finalizing configuration",
                "🏗️ Consider connection pooling for high-volume sources",
            ],
            "functional_ingestion": [
                "🎯 Choose incremental mode when possible for efficiency",
                "🔄 Plan your transformation logic carefully",
                "🛡️ Consider anonymization for sensitive data",
            ],
        }

        return section_suggestions.get(section, [])

    def _analyze_recent_conversation_topics(self) -> List[str]:
        """Analyze recent conversation to identify key topics."""
        topics = []
        recent_messages = self.conversation_history[-5:]  # Last 5 messages

        for message in recent_messages:
            content = message.get("content", "").lower()
            if "error" in content or "invalid" in content:
                topics.append("error")
            if "template" in content:
                topics.append("template")
            if "example" in content:
                topics.append("example")
            if "help" in content:
                topics.append("help")

        return topics

    def _get_empathetic_fallback_response(self, error_message: str) -> AgentResponse:
        """Generate empathetic fallback response when agent processing fails."""
        return AgentResponse(
            message=f"🤔 I'm experiencing some technical difficulties right now, but I'm still here to help you! "
            f"While I work through this issue, I can still provide guidance on ODCS concepts and best practices.\n\n"
            f"**What I can still help with:**\n"
            f"• Explaining ODCS sections and fields\n"
            f"• Providing examples and templates\n"
            f"• Answering questions about data contracts\n"
            f"• Validating your configurations manually\n\n"
            f"What would you like to work on?",
            suggestions=[
                "🔄 Try rephrasing your question in a different way",
                "📚 Ask me to explain a specific ODCS concept",
                "📋 Request an example for the section you're working on",
                "✅ Let me help validate your current configuration manually",
            ],
            next_steps=[
                "Continue building your DataContract step by step",
                "Focus on completing one section at a time",
                "Ask specific questions about fields you're unsure about",
            ],
        )

    def _get_fallback_response(self, error_message: str) -> AgentResponse:
        """Generate fallback response when agent processing fails."""
        return AgentResponse(
            message=f"I'm experiencing technical difficulties: {error_message}. "
            "I can still help you with basic ODCS guidance.",
            suggestions=[
                "Try rephrasing your question",
                "Check the ODCS documentation",
                "Use a template to get started",
            ],
            next_steps=[
                "Continue with manual configuration",
                "Validate your current progress",
            ],
        )

    def _generate_validation_suggestions(self, result: ValidationResult) -> List[str]:
        """Generate suggestions based on validation results."""
        suggestions = []

        for error in result.errors:
            if "email" in error.field.lower():
                suggestions.append("Use a valid email format (user@domain.com)")
            elif "version" in error.field.lower():
                suggestions.append("Use semantic versioning format (1.0.0)")
            elif "required" in error.message.lower():
                suggestions.append(f"The {error.field} field is required")
            else:
                suggestions.append(f"Check the {error.field} field format")

        return suggestions

    def _get_fallback_documentation(
        self, query: str, section: Optional[str]
    ) -> List[Dict[str, Any]]:
        """Provide fallback documentation when RAG system is unavailable."""
        # Basic ODCS documentation snippets
        docs = {
            "metadata": "Contract metadata includes api_version, kind, id, version, status, owner, and contact fields.",
            "scheduling": "Scheduling configuration defines when and how the data contract executes.",
            "technical_ingestion": "Technical ingestion specifies source and target connection parameters.",
            "functional_ingestion": "Functional ingestion defines data transformation and processing logic.",
        }

        relevant_doc = docs.get(section, "General ODCS documentation")

        return [
            {
                "content": relevant_doc,
                "relevance_score": 0.8,
                "source": "fallback_documentation",
                "section": section,
            }
        ]

    def _get_fallback_template(self, template_id: str) -> Dict[str, Any]:
        """Provide fallback template when template system is unavailable."""
        return {
            "id": template_id,
            "name": "Basic Template",
            "description": "Basic ODCS DataContract template",
            "category": "general",
            "industry": None,
            "use_case": "general",
            "template_data": {
                "metadata": {
                    "api_version": "1.0.0",
                    "kind": "DataContract",
                    "id": "example-contract",
                    "version": "1.0.0",
                    "status": "draft",
                    "owner": "data-team",
                    "contact": "data-team@company.com",
                }
            },
            "created_by": "system",
            "created_at": self._get_timestamp(),
        }

    def _generate_field_suggestions(
        self, section: str, field: str, context: Dict[str, Any]
    ) -> List[str]:
        """Generate field value suggestions based on context."""
        suggestions_map = {
            ("metadata", "api_version"): ["1.0.0", "2.0.0", "1.1.0"],
            ("metadata", "kind"): ["DataContract"],
            ("metadata", "status"): ["draft", "active", "deprecated"],
            ("scheduling", "scheduler"): [
                "airflow",
                "databricks",
                "aws-step-functions",
            ],
            ("technical_ingestion", "type"): ["sql-server", "postgresql", "s3"],
            ("functional_ingestion", "type"): [
                "snapshot",
                "accumulation",
                "consolidation",
            ],
            ("functional_ingestion", "mode"): ["full", "incremental"],
        }

        return suggestions_map.get((section, field), [f"Enter {field} value"])

    def _calculate_completeness_score(
        self, section_data: Dict[str, Any], section_name: str
    ) -> float:
        """Calculate completeness score for a section."""
        # Simple completeness calculation based on required fields
        required_fields = {
            "metadata": [
                "api_version",
                "kind",
                "id",
                "version",
                "status",
                "owner",
                "contact",
            ],
            "scheduling": ["scheduler", "schedule"],
            "technical_ingestion": ["environment", "source", "target"],
            "functional_ingestion": ["environment", "ingestion", "source", "target"],
        }

        required = required_fields.get(section_name, [])
        if not required:
            return 1.0

        present = sum(
            1 for field in required if field in section_data and section_data[field]
        )
        return present / len(required)

    def _generate_section_recommendations(
        self, section_data: Dict[str, Any], section_name: str
    ) -> List[str]:
        """Generate recommendations for improving a section."""
        recommendations = []

        if section_name == "metadata":
            if not section_data.get("description"):
                recommendations.append(
                    "Add a description to explain the contract purpose"
                )
            if not section_data.get("tags"):
                recommendations.append("Add tags for better categorization")

        elif section_name == "scheduling":
            if not section_data.get("timeout"):
                recommendations.append("Consider setting a timeout for job execution")

        return recommendations

    def _get_section_best_practices(self, section_name: str) -> List[str]:
        """Get best practices for a specific section."""
        practices = {
            "metadata": [
                "Use semantic versioning for api_version and version",
                "Include descriptive tags for categorization",
                "Ensure contact email is monitored",
            ],
            "scheduling": [
                "Set appropriate timeouts to prevent hanging jobs",
                "Define clear dependencies between tasks",
                "Use execution windows for resource optimization",
            ],
            "technical_ingestion": [
                "Use connection pooling for database sources",
                "Implement retry logic for transient failures",
                "Encrypt sensitive connection parameters",
            ],
            "functional_ingestion": [
                "Choose appropriate ingestion type for your use case",
                "Use incremental mode when possible for efficiency",
                "Configure anonymization for sensitive data",
            ],
        }

        return practices.get(section_name, [])

    def _identify_potential_issues(
        self, section_data: Dict[str, Any], section_name: str
    ) -> List[str]:
        """Identify potential issues in section configuration."""
        issues = []

        if section_name == "functional_ingestion":
            ingestion = section_data.get("ingestion", {})
            if (
                ingestion.get("type") == "snapshot"
                and ingestion.get("mode") == "incremental"
            ):
                issues.append(
                    "Snapshot ingestion with incremental mode may cause data inconsistency"
                )

        return issues

    def _generate_contextual_suggestions(self) -> List[str]:
        """Generate suggestions based on current context."""
        suggestions = []

        if self.current_section:
            suggestions.append(f"Complete the {self.current_section} section")
            suggestions.append("Validate your current configuration")

        suggestions.extend(
            [
                "Use templates to speed up configuration",
                "Ask for help with specific fields",
                "Review best practices for your use case",
            ]
        )

        return suggestions

    def _generate_next_steps(self) -> List[str]:
        """Generate next steps based on current progress."""
        steps = []

        if not self.current_datacontract:
            steps.append("Start with contract metadata")
        elif (
            "metadata" in self.current_datacontract
            and "scheduling" not in self.current_datacontract
        ):
            steps.append("Configure scheduling parameters")
        elif (
            "scheduling" in self.current_datacontract
            and "technical_ingestion" not in self.current_datacontract
        ):
            steps.append("Set up technical ingestion")
        elif (
            "technical_ingestion" in self.current_datacontract
            and "functional_ingestion" not in self.current_datacontract
        ):
            steps.append("Configure functional ingestion")
        else:
            steps.append("Review and validate complete contract")

        return steps

    def _get_static_field_help(self, section: str, field: str) -> str:
        """Get static help text for fields when RAG is unavailable."""
        help_text = {
            (
                "metadata",
                "api_version",
            ): "The version of the ODCS specification (e.g., 1.0.0)",
            ("metadata", "kind"): "The type of contract, must be 'DataContract'",
            ("metadata", "id"): "Unique identifier for this contract",
            ("metadata", "version"): "Version of this specific contract (e.g., 1.0.0)",
            ("metadata", "status"): "Contract status: draft, active, or deprecated",
            ("metadata", "owner"): "Team or individual responsible for this contract",
            ("metadata", "contact"): "Email address for contract support",
            (
                "scheduling",
                "scheduler",
            ): "Orchestration tool (e.g., airflow, databricks)",
            ("scheduling", "schedule"): "Execution schedule configuration",
        }

        return help_text.get((section, field), f"Help for {field} in {section} section")

    def _get_timestamp(self) -> str:
        """Get current timestamp as ISO string."""
        from datetime import datetime

        return datetime.now().isoformat()
