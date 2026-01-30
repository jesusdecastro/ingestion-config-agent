"""Generate structured documentation from Pydantic models for RAG system."""

import logging
from typing import Any

from pydantic import BaseModel

from ..models.base import ODCSBaseModel
from .models import DocumentMetadata, DocumentType, KnowledgeDocument

logger = logging.getLogger(__name__)


class FieldDocumentation(ODCSBaseModel):
    """Documentation for a single Pydantic field."""

    field_name: str
    field_path: str  # e.g., "metadata.id"
    section: str  # e.g., "metadata"
    title: str
    description: str
    field_type: str
    is_required: bool
    default_value: Any | None = None
    validation_rules: list[str] = []
    examples: list[str] = []
    related_fields: list[str] = []
    common_values: list[str] = []
    best_practices: list[str] = []


class PydanticDocumentGenerator:
    """Generate RAG documents from Pydantic models."""

    def __init__(self):
        """Initialize document generator."""
        self.generated_docs: dict[str, KnowledgeDocument] = {}
        logger.info("PydanticDocumentGenerator initialized")

    def generate_field_documentation(
        self, model: type[BaseModel], section_name: str | None = None
    ) -> list[FieldDocumentation]:
        """Generate documentation for all fields in a Pydantic model.

        :param model: Pydantic model class
        :param section_name: Optional section name override
        :returns: List of field documentation objects
        """
        if not issubclass(model, BaseModel):
            raise ValueError(f"{model.__name__} is not a Pydantic model")

        section = section_name or model.__name__.lower()
        field_docs = []

        for field_name, field_info in model.model_fields.items():
            field_path = f"{section}.{field_name}"

            # Extract field information
            description = field_info.description or f"{field_name} field"
            field_type = str(field_info.annotation)
            is_required = field_info.is_required()
            default_value = field_info.default if not is_required else None

            # Extract validation rules
            validation_rules = self._extract_validation_rules(field_info)

            # Generate examples
            examples = self._generate_examples(field_name, field_type)

            # Create field documentation
            field_doc = FieldDocumentation(
                field_name=field_name,
                field_path=field_path,
                section=section,
                title=self._format_title(field_name),
                description=description,
                field_type=field_type,
                is_required=is_required,
                default_value=default_value,
                validation_rules=validation_rules,
                examples=examples,
                related_fields=[],  # Will be populated later
                common_values=[],  # Will be populated from data
                best_practices=[],  # Will be populated from knowledge base
            )

            field_docs.append(field_doc)
            logger.debug("Generated documentation for field: %s", field_path)

        logger.info(
            "Generated documentation for %d fields in %s", len(field_docs), section
        )
        return field_docs

    def generate_knowledge_documents(
        self, field_docs: list[FieldDocumentation]
    ) -> list[KnowledgeDocument]:
        """Convert field documentation to knowledge documents for RAG.

        :param field_docs: List of field documentation
        :returns: List of knowledge documents
        """
        knowledge_docs = []

        for field_doc in field_docs:
            # Create document content
            content = self._format_field_content(field_doc)

            # Create metadata
            metadata = DocumentMetadata(
                title=f"{field_doc.section}.{field_doc.field_name}",
                description=field_doc.description,
                document_type=DocumentType.DOCUMENTATION,
                category_path=[field_doc.section, "fields"],
                tags=[
                    field_doc.section,
                    field_doc.field_name,
                    "field",
                    "required" if field_doc.is_required else "optional",
                ],
                keywords=[field_doc.field_name, field_doc.section],
                complexity_level="beginner",
                quality_score=85,
            )

            # Create knowledge document
            doc = KnowledgeDocument(
                id=f"field_{field_doc.field_path}",
                content=content,
                metadata=metadata,
            )

            knowledge_docs.append(doc)
            self.generated_docs[doc.id] = doc

        logger.info("Generated %d knowledge documents", len(knowledge_docs))
        return knowledge_docs

    def _extract_validation_rules(self, field_info: Any) -> list[str]:
        """Extract validation rules from field info.

        :param field_info: Pydantic field info
        :returns: List of validation rule descriptions
        """
        rules = []

        # Check for required
        if field_info.is_required():
            rules.append("Field is required")

        # Check for constraints (if available)
        if hasattr(field_info, "constraints"):
            constraints = field_info.constraints
            if constraints:
                if hasattr(constraints, "min_length"):
                    rules.append(f"Minimum length: {constraints.min_length}")
                if hasattr(constraints, "max_length"):
                    rules.append(f"Maximum length: {constraints.max_length}")
                if hasattr(constraints, "pattern"):
                    rules.append(f"Must match pattern: {constraints.pattern}")

        return rules

    def _generate_examples(self, field_name: str, field_type: str) -> list[str]:
        """Generate example values for a field.

        :param field_name: Field name
        :param field_type: Field type
        :returns: List of example values
        """
        examples = []

        # Generate examples based on field name patterns
        if "id" in field_name.lower():
            examples = [
                "customer-data-v1",
                "sales-analytics",
                "user-behavior-tracking",
            ]
        elif "name" in field_name.lower():
            examples = ["Customer Data", "Sales Analytics", "User Behavior"]
        elif "version" in field_name.lower():
            examples = ["1.0.0", "2.1.0", "3.0.0-beta"]
        elif "owner" in field_name.lower():
            examples = ["data-team", "analytics-team", "engineering-team"]
        elif "email" in field_name.lower():
            examples = ["user@example.com", "admin@company.com"]
        elif "url" in field_name.lower():
            examples = [
                "https://example.com",
                "https://api.example.com/v1",
            ]
        elif "path" in field_name.lower():
            examples = ["/data/raw", "/data/processed", "s3://bucket/path"]
        elif "bucket" in field_name.lower():
            examples = ["my-data-bucket", "analytics-bucket"]

        return examples

    def _format_title(self, field_name: str) -> str:
        """Format field name as title.

        :param field_name: Field name in snake_case
        :returns: Formatted title
        """
        return " ".join(word.capitalize() for word in field_name.split("_"))

    def _format_field_content(self, field_doc: FieldDocumentation) -> str:
        """Format field documentation as content string.

        :param field_doc: Field documentation
        :returns: Formatted content string
        """
        lines = []

        # Title and description
        lines.append(f"# {field_doc.title}")
        lines.append("")
        lines.append(field_doc.description)
        lines.append("")

        # Field details
        lines.append("## Field Details")
        lines.append(f"- **Path**: `{field_doc.field_path}`")
        lines.append(f"- **Type**: `{field_doc.field_type}`")
        lines.append(f"- **Required**: {'Yes' if field_doc.is_required else 'No'}")
        if field_doc.default_value is not None:
            lines.append(f"- **Default**: `{field_doc.default_value}`")
        lines.append("")

        # Validation rules
        if field_doc.validation_rules:
            lines.append("## Validation Rules")
            for rule in field_doc.validation_rules:
                lines.append(f"- {rule}")
            lines.append("")

        # Examples
        if field_doc.examples:
            lines.append("## Examples")
            for example in field_doc.examples:
                lines.append(f"- `{example}`")
            lines.append("")

        # Best practices
        if field_doc.best_practices:
            lines.append("## Best Practices")
            for practice in field_doc.best_practices:
                lines.append(f"- {practice}")
            lines.append("")

        # Related fields
        if field_doc.related_fields:
            lines.append("## Related Fields")
            for related in field_doc.related_fields:
                lines.append(f"- `{related}`")
            lines.append("")

        return "\n".join(lines)

    def get_generated_documents(self) -> list[KnowledgeDocument]:
        """Get all generated documents.

        :returns: List of generated knowledge documents
        """
        return list(self.generated_docs.values())

    def clear_cache(self) -> None:
        """Clear generated documents cache."""
        self.generated_docs.clear()
        logger.info("Cleared document generator cache")
