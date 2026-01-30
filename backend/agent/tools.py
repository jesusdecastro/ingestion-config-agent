"""
ODCS-specific tools for Strands Agent.

This module contains tool implementations that provide the agent with
capabilities for validation, documentation search, template management,
and contextual assistance.
"""

import logging
from typing import Any

from strands import tool

from ..models import (
    ValidationResult,
)

logger = logging.getLogger(__name__)


class ODCSTools:
    """
    Collection of ODCS-specific tools for the Strands Agent.

    These tools provide the agent with capabilities to:
    - Validate DataContract sections using Pydantic models
    - Search ODCS documentation and examples
    - Load and manage templates
    - Suggest field values based on context
    - Analyze sections for improvements
    """

    def __init__(
        self,
        validator=None,
        rag_system=None,
        template_system=None,
        session_state=None,
    ):
        """
        Initialize ODCS tools.

        Args:
            validator: Pydantic validator for DataContract validation
            rag_system: RAG system for knowledge retrieval
            template_system: Template management system
            session_state: Streamlit session state for UI updates
        """
        self.validator = validator
        self.rag_system = rag_system
        self.template_system = template_system
        self.session_state = session_state

    @tool
    def propose_contract_changes(self, new_content: str, reason: str) -> dict[str, Any]:
        """
        Propose changes to the DataContract for user review and approval.

        Use this tool when you want to generate or modify a complete DataContract
        and present it to the user for approval. The changes will appear in the
        IDE with Accept/Reject buttons.

        Args:
            new_content: Complete YAML or JSON content of the proposed contract
            reason: Clear explanation of what changes were made and why

        Returns:
            Dictionary with status and message

        Example:
            propose_contract_changes(
                new_content="dataContractSpecification: 1.0.0\\nid: customer_orders...",
                reason="Created complete contract with metadata, servers, models, and scheduling"
            )
        """
        try:
            if self.session_state is None:
                return {
                    "status": "error",
                    "message": "Session state not available. Cannot propose changes.",
                }

            # Validate the content format
            try:
                import yaml

                yaml.safe_load(new_content)
                content_format = "yaml"
            except Exception:
                try:
                    import json

                    json.loads(new_content)
                    content_format = "json"
                except Exception:
                    return {
                        "status": "error",
                        "message": "Proposed content is not valid YAML or JSON",
                    }

            # Set pending approval in session state
            self.session_state["pending_approval"] = {
                "new_content": new_content,
                "reason": reason,
                "format": content_format,
            }

            return {
                "status": "success",
                "message": f"Proposed changes are ready for review. The user will see an approval banner with the {content_format.upper()} content.",
                "instruction": "Tell the user: 'Review the proposed changes above and click Accept to apply them to the editor.'",
            }

        except Exception as e:
            logger.error(f"Error proposing contract changes: {e}")
            return {
                "status": "error",
                "message": f"Failed to propose changes: {str(e)}",
            }

    @tool
    def validate_datacontract(self, contract_data: dict[str, Any]) -> dict[str, Any]:
        """
        Validates a DataContract against ODCS specification using Pydantic models.

        This tool performs comprehensive validation of DataContract sections,
        checking field types, required fields, and business rules.

        Args:
            contract_data: Dictionary containing DataContract sections

        Returns:
            Dictionary with validation results, errors, and suggestions

        Example:
            {
                "is_valid": true,
                "errors": [],
                "warnings": ["Consider adding description"],
                "suggestions": ["Add tags for better categorization"]
            }
        """
        try:
            if not self.validator:
                return {
                    "is_valid": False,
                    "error": "Validator not available",
                    "suggestions": ["Initialize validator before validation"],
                }

            # Import validator class
            from ..models.validators import DataContractValidator

            # Create validator instance from contract data
            validator_instance = DataContractValidator(**contract_data)
            result = validator_instance.validate_full()

            return {
                "is_valid": result.is_valid,
                "errors": [
                    {
                        "field": error.field,
                        "message": error.message,
                        "expected_type": error.expected_type,
                        "current_value": (
                            str(error.current_value) if error.current_value else None
                        ),
                    }
                    for error in result.errors
                ],
                "warnings": result.warnings,
                "suggestions": self._generate_validation_suggestions(result),
            }

        except Exception as e:
            logger.error(f"Validation error: {e}")
            return {
                "is_valid": False,
                "error": str(e),
                "suggestions": [
                    "Check data format and required fields",
                    "Ensure all sections are properly structured",
                    "Verify field types match ODCS specification",
                ],
            }

    @tool
    def search_odcs_documentation(
        self, query: str, section: str | None = None, max_results: int = 5
    ) -> list[dict[str, Any]]:
        """
        Searches ODCS documentation and examples using RAG system.

        This tool retrieves relevant documentation snippets, examples,
        and best practices from the ODCS knowledge base.

        Args:
            query: Search query string (e.g., "metadata fields", "scheduling examples")
            section: Optional ODCS section to filter results (metadata, scheduling, etc.)
            max_results: Maximum number of results to return

        Returns:
            List of relevant documentation snippets and examples

        Example:
            [
                {
                    "content": "The metadata section contains contract identification...",
                    "relevance_score": 0.95,
                    "source": "odcs_specification.md",
                    "section": "metadata"
                }
            ]
        """
        try:
            if not self.rag_system:
                # Fallback to basic documentation
                return self._get_fallback_documentation(query, section, max_results)

            # Use RAG system for search
            results = self.rag_system.search(query, section=section, k=max_results)

            return [
                {
                    "content": result.content,
                    "relevance_score": result.relevance_score,
                    "source": result.source,
                    "section": result.section,
                }
                for result in results
            ]

        except Exception as e:
            logger.error(f"Documentation search error: {e}")
            return self._get_fallback_documentation(query, section, max_results)

    @tool
    def load_template(self, template_id: str) -> dict[str, Any]:
        """
        Loads a predefined ODCS template by ID.

        This tool retrieves template data that can be used to pre-populate
        DataContract sections with common configurations.

        Args:
            template_id: Unique identifier for the template (e.g., "finance-batch", "retail-streaming")

        Returns:
            Dictionary containing template data and metadata

        Example:
            {
                "id": "finance-batch",
                "name": "Finance Batch Processing",
                "description": "Template for financial data batch processing",
                "category": "finance",
                "template_data": {...}
            }
        """
        try:
            if not self.template_system:
                return self._get_fallback_template(template_id)

            template = self.template_system.load_template(template_id)

            return {
                "id": template.id,
                "name": template.name,
                "description": template.description,
                "category": template.category,
                "industry": template.industry,
                "use_case": template.use_case,
                "template_data": template.template_data,
                "created_by": template.created_by,
                "created_at": template.created_at,
            }

        except Exception as e:
            logger.error(f"Template loading error: {e}")
            return self._get_fallback_template(template_id)

    @tool
    def suggest_field_values(
        self, section: str, field: str, context: dict[str, Any] | None = None
    ) -> list[str]:
        """
        Suggests appropriate values for a specific field based on context.

        This tool provides intelligent suggestions for field values based on
        the field type, section context, and user's previous inputs.

        Args:
            section: ODCS section name (metadata, scheduling, technical_ingestion, functional_ingestion)
            field: Field name within the section (e.g., "status", "scheduler", "type")
            context: Optional context information (industry, use_case, environment)

        Returns:
            List of suggested values

        Example:
            ["draft", "active", "deprecated"] for metadata.status field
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
    def analyze_section(
        self, section_data: dict[str, Any], section_name: str
    ) -> dict[str, Any]:
        """
        Analyzes a completed section for improvements and best practices.

        This tool evaluates section completeness, identifies potential issues,
        and provides recommendations for optimization.

        Args:
            section_data: Section data to analyze
            section_name: Name of the ODCS section

        Returns:
            Dictionary with analysis results and recommendations

        Example:
            {
                "completeness_score": 0.85,
                "recommendations": ["Add description field", "Include tags"],
                "best_practices": ["Use semantic versioning"],
                "potential_issues": []
            }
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
                "validation_status": self._validate_section_quick(
                    section_data, section_name
                ),
            }

            return analysis

        except Exception as e:
            logger.error(f"Section analysis error: {e}")
            return {
                "error": str(e),
                "recommendations": ["Unable to analyze section at this time"],
                "completeness_score": 0.0,
            }

    @tool
    def get_field_help(self, section: str, field: str) -> dict[str, Any]:
        """
        Provides detailed help information for a specific field.

        This tool returns comprehensive help including field description,
        examples, validation rules, and common values.

        Args:
            section: ODCS section name
            field: Field name

        Returns:
            Dictionary with help information

        Example:
            {
                "description": "Unique identifier for the contract",
                "examples": ["customer-data-v1", "sales-analytics"],
                "validation_rules": ["Must be non-empty", "Should be kebab-case"],
                "common_values": []
            }
        """
        try:
            help_info = {
                "description": self._get_field_description(section, field),
                "examples": self._get_field_examples(section, field),
                "validation_rules": self._get_field_validation_rules(section, field),
                "common_values": self._get_common_field_values(section, field),
                "related_fields": self._get_related_fields(section, field),
            }

            return help_info

        except Exception as e:
            logger.error(f"Error getting field help: {e}")
            return {
                "description": f"Help not available for {field} in {section}",
                "examples": [],
                "validation_rules": [],
                "common_values": [],
                "related_fields": [],
            }

    def _generate_validation_suggestions(self, result: ValidationResult) -> list[str]:
        """Generate suggestions based on validation results."""
        suggestions = []

        for error in result.errors:
            field_lower = error.field.lower()
            message_lower = error.message.lower()

            if "email" in field_lower or "contact" in field_lower:
                suggestions.append("Use a valid email format (user@domain.com)")
            elif "version" in field_lower:
                suggestions.append("Use semantic versioning format (1.0.0)")
            elif "required" in message_lower or "missing" in message_lower:
                suggestions.append(
                    f"The {error.field} field is required and cannot be empty"
                )
            elif "pattern" in message_lower or "format" in message_lower:
                suggestions.append(f"Check the {error.field} field format")
            elif "enum" in message_lower or "choice" in message_lower:
                suggestions.append(f"Use a valid value for {error.field}")
            else:
                suggestions.append(f"Review the {error.field} field configuration")

        # Add general suggestions if no specific ones
        if not suggestions and result.errors:
            suggestions.extend(
                [
                    "Check all required fields are filled",
                    "Verify field formats match ODCS specification",
                    "Review field types and values",
                ]
            )

        return suggestions

    def _get_fallback_documentation(
        self, query: str, section: str | None, max_results: int
    ) -> list[dict[str, Any]]:
        """Provide fallback documentation when RAG system is unavailable."""
        # Basic ODCS documentation snippets
        docs = {
            "metadata": {
                "content": "Contract metadata includes api_version (ODCS spec version), kind (must be 'DataContract'), id (unique identifier), version (contract version), status (draft/active/deprecated), owner (responsible team), and contact (support email).",
                "examples": "api_version: '1.0.0', kind: 'DataContract', id: 'customer-data-v1', status: 'active'",
            },
            "scheduling": {
                "content": "Scheduling configuration defines when and how the data contract executes. Includes scheduler (orchestration tool), schedule (frequency), timeout (max execution time), and dependencies.",
                "examples": "scheduler: 'airflow', schedule: {'cron': '0 2 * * *'}, timeout: 3600",
            },
            "technical_ingestion": {
                "content": "Technical ingestion specifies source and target connection parameters for data extraction. Includes environment config, source connection details, and target storage configuration.",
                "examples": "source: {'type': 'sql-server', 'connection': {...}}, target: {'type': 's3', 'bucket': 'data-lake'}",
            },
            "functional_ingestion": {
                "content": "Functional ingestion defines data transformation and processing logic. Includes ingestion type (snapshot/accumulation/consolidation), mode (full/incremental), and anonymization rules.",
                "examples": "ingestion: {'type': 'snapshot', 'mode': 'full'}, anonymization: {'methods': {...}}",
            },
        }

        # Find relevant documentation
        results = []

        if section and section in docs:
            doc_info = docs[section]
            results.append(
                {
                    "content": doc_info["content"],
                    "relevance_score": 0.9,
                    "source": "fallback_documentation",
                    "section": section,
                    "examples": doc_info.get("examples", ""),
                }
            )
        else:
            # Search across all sections
            for sec_name, doc_info in docs.items():
                if any(
                    term in doc_info["content"].lower()
                    for term in query.lower().split()
                ):
                    results.append(
                        {
                            "content": doc_info["content"],
                            "relevance_score": 0.7,
                            "source": "fallback_documentation",
                            "section": sec_name,
                            "examples": doc_info.get("examples", ""),
                        }
                    )

        # Limit results
        return results[:max_results]

    def _get_fallback_template(self, template_id: str) -> dict[str, Any]:
        """Provide fallback template when template system is unavailable."""
        # Basic template based on template_id
        templates = {
            "basic": {
                "name": "Basic DataContract",
                "description": "Basic ODCS DataContract template",
                "category": "general",
                "template_data": {
                    "metadata": {
                        "api_version": "1.0.0",
                        "kind": "DataContract",
                        "id": "example-contract",
                        "version": "1.0.0",
                        "status": "draft",
                        "owner": "data-team",
                        "contact": "data-team@company.com",
                    },
                    "scheduling": {
                        "scheduler": "airflow",
                        "schedule": {"cron": "0 2 * * *"},
                    },
                },
            },
            "finance": {
                "name": "Finance DataContract",
                "description": "Template for financial data processing",
                "category": "finance",
                "template_data": {
                    "metadata": {
                        "api_version": "1.0.0",
                        "kind": "DataContract",
                        "id": "finance-data-contract",
                        "version": "1.0.0",
                        "status": "draft",
                        "owner": "finance-team",
                        "contact": "finance-data@company.com",
                        "tags": ["finance", "regulatory", "batch"],
                    }
                },
            },
        }

        template_data = templates.get(template_id, templates["basic"])

        return {
            "id": template_id,
            "name": template_data["name"],
            "description": template_data["description"],
            "category": template_data["category"],
            "industry": template_data.get("industry"),
            "use_case": template_data.get("use_case", "general"),
            "template_data": template_data["template_data"],
            "created_by": "system",
            "created_at": self._get_timestamp(),
        }

    def _generate_field_suggestions(
        self, section: str, field: str, context: dict[str, Any]
    ) -> list[str]:
        """Generate field value suggestions based on context."""
        # Comprehensive suggestions map
        suggestions_map = {
            # Metadata section
            ("metadata", "api_version"): ["1.0.0", "2.0.0", "1.1.0"],
            ("metadata", "kind"): ["DataContract"],
            ("metadata", "status"): ["draft", "active", "deprecated"],
            ("metadata", "owner"): ["data-team", "analytics-team", "engineering-team"],
            # Scheduling section
            ("scheduling", "scheduler"): [
                "airflow",
                "databricks",
                "aws-step-functions",
                "azure-data-factory",
            ],
            # Technical ingestion
            ("technical_ingestion", "type"): [
                "sql-server",
                "postgresql",
                "mysql",
                "oracle",
                "s3",
                "azure-blob",
            ],
            # Functional ingestion
            ("functional_ingestion", "type"): [
                "snapshot",
                "accumulation",
                "consolidation",
            ],
            ("functional_ingestion", "mode"): ["full", "incremental"],
        }

        # Get base suggestions
        base_suggestions = suggestions_map.get((section, field), [])

        # Add context-aware suggestions
        context_suggestions = []

        # Industry-specific suggestions
        industry = context.get("industry")
        if industry == "finance" and field == "owner":
            context_suggestions.extend(["risk-team", "compliance-team", "trading-team"])
        elif industry == "healthcare" and field == "owner":
            context_suggestions.extend(["clinical-data-team", "research-team"])
        elif industry == "retail" and field == "owner":
            context_suggestions.extend(
                ["retail-analytics", "inventory-team", "marketing-team"]
            )

        # Environment-specific suggestions
        environment = context.get("environment")
        if (
            environment == "aws"
            and section == "technical_ingestion"
            and field == "type"
        ):
            context_suggestions.extend(["s3", "rds", "redshift", "dynamodb"])
        elif (
            environment == "azure"
            and section == "technical_ingestion"
            and field == "type"
        ):
            context_suggestions.extend(["azure-blob", "azure-sql", "cosmos-db"])

        # Combine and deduplicate
        all_suggestions = base_suggestions + context_suggestions
        return list(
            dict.fromkeys(all_suggestions)
        )  # Remove duplicates while preserving order

    def _calculate_completeness_score(
        self, section_data: dict[str, Any], section_name: str
    ) -> float:
        """Calculate completeness score for a section."""
        # Define required and optional fields for each section
        field_weights = {
            "metadata": {
                "required": [
                    "api_version",
                    "kind",
                    "id",
                    "version",
                    "status",
                    "owner",
                    "contact",
                ],
                "optional": ["description", "tags"],
            },
            "scheduling": {
                "required": ["scheduler", "schedule"],
                "optional": ["timeout", "dependencies", "execution_window"],
            },
            "technical_ingestion": {
                "required": ["environment", "source", "target"],
                "optional": [],
            },
            "functional_ingestion": {
                "required": ["environment", "ingestion", "source", "target"],
                "optional": ["anonymization"],
            },
        }

        section_fields = field_weights.get(
            section_name, {"required": [], "optional": []}
        )
        required_fields = section_fields["required"]
        optional_fields = section_fields["optional"]

        if not required_fields:
            return 1.0

        # Calculate score based on required and optional fields
        required_score = sum(
            1
            for field in required_fields
            if field in section_data
            and section_data[field] is not None
            and section_data[field] != ""
        ) / len(required_fields)

        optional_score = 0.0
        if optional_fields:
            optional_score = sum(
                1
                for field in optional_fields
                if field in section_data
                and section_data[field] is not None
                and section_data[field] != ""
            ) / len(optional_fields)

        # Weight required fields more heavily (80% required, 20% optional)
        return (required_score * 0.8) + (optional_score * 0.2)

    def _generate_section_recommendations(
        self, section_data: dict[str, Any], section_name: str
    ) -> list[str]:
        """Generate recommendations for improving a section."""
        recommendations = []

        if section_name == "metadata":
            if not section_data.get("description"):
                recommendations.append(
                    "Add a description to explain the contract purpose and scope"
                )
            if not section_data.get("tags"):
                recommendations.append(
                    "Add tags for better categorization and searchability"
                )
            if section_data.get("status") == "draft":
                recommendations.append(
                    "Consider updating status to 'active' when ready for production"
                )

        elif section_name == "scheduling":
            if not section_data.get("timeout"):
                recommendations.append(
                    "Consider setting a timeout to prevent long-running jobs"
                )
            if not section_data.get("dependencies"):
                recommendations.append(
                    "Define dependencies if this contract depends on other data sources"
                )

        elif section_name == "technical_ingestion":
            source = section_data.get("source", {})
            if not source.get("connection"):
                recommendations.append(
                    "Ensure source connection parameters are properly configured"
                )

        elif section_name == "functional_ingestion":
            ingestion = section_data.get("ingestion", {})
            if (
                ingestion.get("type") == "snapshot"
                and ingestion.get("mode") == "incremental"
            ):
                recommendations.append(
                    "Consider using 'full' mode with 'snapshot' type for consistency"
                )
            if not section_data.get("anonymization"):
                recommendations.append(
                    "Consider adding anonymization rules for sensitive data"
                )

        return recommendations

    def _get_section_best_practices(self, section_name: str) -> list[str]:
        """Get best practices for a specific section."""
        practices = {
            "metadata": [
                "Use semantic versioning (major.minor.patch) for api_version and version",
                "Include descriptive tags that reflect data domain and use case",
                "Ensure contact email is actively monitored by the data team",
                "Use kebab-case for contract IDs (e.g., 'customer-data-v1')",
                "Keep descriptions concise but informative",
            ],
            "scheduling": [
                "Set appropriate timeouts to prevent hanging jobs (typically 1-4 hours)",
                "Define clear dependencies between tasks to ensure proper execution order",
                "Use execution windows for resource optimization during off-peak hours",
                "Consider timezone implications for global deployments",
                "Use cron expressions for predictable scheduling patterns",
            ],
            "technical_ingestion": [
                "Use connection pooling for database sources to improve performance",
                "Implement retry logic with exponential backoff for transient failures",
                "Encrypt sensitive connection parameters using secrets management",
                "Use read replicas for source databases to avoid impacting production",
                "Configure appropriate batch sizes for optimal throughput",
            ],
            "functional_ingestion": [
                "Choose 'incremental' mode when possible for efficiency and cost savings",
                "Use 'snapshot' type for point-in-time data consistency",
                "Configure anonymization for PII and sensitive data fields",
                "Implement data quality checks and validation rules",
                "Use partitioning strategies for large datasets",
            ],
        }

        return practices.get(section_name, [])

    def _identify_potential_issues(
        self, section_data: dict[str, Any], section_name: str
    ) -> list[str]:
        """Identify potential issues in section configuration."""
        issues = []

        if section_name == "metadata":
            if section_data.get("status") == "deprecated":
                issues.append(
                    "Deprecated contracts should have migration plans documented"
                )

        elif section_name == "functional_ingestion":
            ingestion = section_data.get("ingestion", {})
            ingestion_type = ingestion.get("type")
            ingestion_mode = ingestion.get("mode")

            if ingestion_type == "snapshot" and ingestion_mode == "incremental":
                issues.append(
                    "Snapshot ingestion with incremental mode may cause data inconsistency"
                )
            elif ingestion_type == "accumulation" and ingestion_mode == "full":
                issues.append(
                    "Full mode with accumulation type may lead to data duplication"
                )

            # Check anonymization conflicts
            anonymization = section_data.get("anonymization", {})
            if anonymization and "methods" in anonymization:
                methods = anonymization["methods"]
                if isinstance(methods, dict):
                    for field, method in methods.items():
                        if "id" in field.lower() and method in ["hash", "mask"]:
                            issues.append(
                                f"Anonymizing ID field '{field}' may break referential integrity"
                            )

        return issues

    def _validate_section_quick(
        self, section_data: dict[str, Any], section_name: str
    ) -> dict[str, Any]:
        """Quick validation check for a section."""
        try:
            if section_name == "metadata":
                from ..models.validators import ContractMetadataValidator

                ContractMetadataValidator(**section_data)
            elif section_name == "scheduling":
                from ..models.validators import SchedulingValidator

                SchedulingValidator(**section_data)
            elif section_name == "technical_ingestion":
                from ..models.validators import TechnicalIngestionValidator

                TechnicalIngestionValidator(**section_data)
            elif section_name == "functional_ingestion":
                from ..models.validators import FunctionalIngestionValidator

                FunctionalIngestionValidator(**section_data)

            return {"is_valid": True, "errors": []}

        except Exception as e:
            return {"is_valid": False, "errors": [str(e)]}

    def _get_field_description(self, section: str, field: str) -> str:
        """Get description for a specific field."""
        descriptions = {
            (
                "metadata",
                "api_version",
            ): "Version of the ODCS specification this contract follows",
            ("metadata", "kind"): "Type of contract, must be 'DataContract' for ODCS",
            (
                "metadata",
                "id",
            ): "Unique identifier for this contract across the organization",
            ("metadata", "version"): "Version of this specific contract instance",
            ("metadata", "status"): "Current lifecycle status of the contract",
            (
                "metadata",
                "description",
            ): "Human-readable description of the contract purpose",
            (
                "metadata",
                "tags",
            ): "Classification tags for categorization and discovery",
            (
                "metadata",
                "owner",
            ): "Team or individual responsible for maintaining this contract",
            (
                "metadata",
                "contact",
            ): "Email address for support and questions about this contract",
            (
                "scheduling",
                "scheduler",
            ): "Orchestration tool used to execute this contract",
            (
                "scheduling",
                "schedule",
            ): "When and how frequently this contract should execute",
            (
                "scheduling",
                "timeout",
            ): "Maximum time allowed for contract execution (seconds)",
            (
                "scheduling",
                "dependencies",
            ): "Other contracts or processes this contract depends on",
            ("scheduling", "execution_window"): "Time window when execution is allowed",
        }

        return descriptions.get(
            (section, field), f"Configuration for {field} in {section} section"
        )

    def _get_field_examples(self, section: str, field: str) -> list[str]:
        """Get examples for a specific field."""
        examples = {
            ("metadata", "api_version"): ["1.0.0", "2.1.0"],
            ("metadata", "kind"): ["DataContract"],
            ("metadata", "id"): [
                "customer-data-v1",
                "sales-analytics",
                "user-behavior-tracking",
            ],
            ("metadata", "version"): ["1.0.0", "2.1.3", "0.9.0-beta"],
            ("metadata", "status"): ["draft", "active", "deprecated"],
            ("metadata", "owner"): [
                "data-engineering",
                "analytics-team",
                "customer-insights",
            ],
            ("metadata", "contact"): ["data-team@company.com", "analytics@company.com"],
            ("scheduling", "scheduler"): [
                "airflow",
                "databricks",
                "aws-step-functions",
            ],
            ("scheduling", "schedule"): [
                '{"cron": "0 2 * * *"}',
                '{"interval": "daily"}',
            ],
        }

        return examples.get((section, field), [])

    def _get_field_validation_rules(self, section: str, field: str) -> list[str]:
        """Get validation rules for a specific field."""
        rules = {
            ("metadata", "api_version"): [
                "Must follow semantic versioning (x.y.z)",
                "Required field",
            ],
            ("metadata", "kind"): ["Must be exactly 'DataContract'", "Required field"],
            ("metadata", "id"): [
                "Must be non-empty",
                "Should use kebab-case",
                "Required field",
            ],
            ("metadata", "version"): [
                "Must follow semantic versioning (x.y.z)",
                "Required field",
            ],
            ("metadata", "status"): [
                "Must be one of: draft, active, deprecated",
                "Required field",
            ],
            ("metadata", "contact"): ["Must be valid email format", "Required field"],
            ("metadata", "owner"): ["Must be non-empty", "Required field"],
        }

        return rules.get((section, field), [])

    def _get_common_field_values(self, section: str, field: str) -> list[str]:
        """Get common values for a specific field."""
        common_values = {
            ("metadata", "status"): ["draft", "active"],
            ("scheduling", "scheduler"): ["airflow", "databricks"],
            ("functional_ingestion", "type"): ["snapshot", "accumulation"],
            ("functional_ingestion", "mode"): ["full", "incremental"],
        }

        return common_values.get((section, field), [])

    def _get_related_fields(self, section: str, field: str) -> list[str]:
        """Get fields related to the specified field."""
        related = {
            ("metadata", "id"): ["version", "owner"],
            ("metadata", "version"): ["id", "status"],
            ("scheduling", "schedule"): ["timeout", "execution_window"],
            ("functional_ingestion", "type"): ["mode"],
            ("functional_ingestion", "mode"): ["type"],
        }

        return related.get((section, field), [])

    def _get_timestamp(self) -> str:
        """Get current timestamp as ISO string."""
        from datetime import datetime

        return datetime.now().isoformat()
