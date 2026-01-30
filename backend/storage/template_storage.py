"""
Local template storage implementation.

Provides concrete implementation of template storage operations for local development,
including template management, categorization, search functionality, and metadata handling.
Enhanced to support ODCSTemplate model with hierarchical categorization and advanced search.
"""

import json
import logging
import re
from datetime import datetime
from pathlib import Path
from typing import Any

from ..models.system_models import SearchResult, Template
from ..templates.models import ComplexityLevel, ODCSTemplate, TemplateCategory
from .base import BaseStorage, StorageError, TemplateNotFoundError, TemplateStorage

# Set up logging
logger = logging.getLogger(__name__)


class LocalTemplateStorage(TemplateStorage):
    """
    Local filesystem implementation of template storage.

    Enhanced to support both legacy Template and new ODCSTemplate models with:
    - Hierarchical category organization (Industry → Use Case → Complexity)
    - Advanced search with multiple filters
    - Template versioning and custom template management
    - Metadata indexing for efficient retrieval
    """

    def __init__(self, file_storage: BaseStorage, templates_dir: str = "templates"):
        """
        Initialize the template storage.

        :param file_storage: Base storage backend for file operations
        :param templates_dir: Directory for storing templates
        """
        self.file_storage = file_storage
        self.templates_dir = templates_dir
        self.metadata_file = f"{templates_dir}/metadata.json"
        self.category_index_file = f"{templates_dir}/category_index.json"

        # Ensure templates directory exists
        self.file_storage.create_directory(templates_dir)

        # Create hierarchical category directories
        self._create_hierarchical_directories()

        # Initialize metadata and index files if they don't exist
        if not self.file_storage.exists(self.metadata_file):
            self._save_metadata({})

        if not self.file_storage.exists(self.category_index_file):
            self._save_category_index({})

        logger.info(
            "LocalTemplateStorage initialized with directory: %s", templates_dir
        )

    def _create_hierarchical_directories(self) -> None:
        """Create hierarchical category directories for enhanced organization."""
        # Industry categories
        industries = [
            "finance",
            "healthcare",
            "retail",
            "manufacturing",
            "technology",
            "government",
            "education",
            "custom",
        ]

        # Use case categories
        use_cases = [
            "batch_processing",
            "real_time_streaming",
            "data_lake_ingestion",
            "api_integration",
            "file_processing",
            "database_sync",
            "analytics_pipeline",
            "general",
        ]

        # Complexity levels
        complexity_levels = ["beginner", "intermediate", "advanced"]

        # Create hierarchical structure: industry/use_case/complexity
        for industry in industries:
            industry_dir = f"{self.templates_dir}/{industry}"
            self.file_storage.create_directory(industry_dir)

            for use_case in use_cases:
                use_case_dir = f"{industry_dir}/{use_case}"
                self.file_storage.create_directory(use_case_dir)

                for complexity in complexity_levels:
                    complexity_dir = f"{use_case_dir}/{complexity}"
                    self.file_storage.create_directory(complexity_dir)

        # Create legacy compatibility directories
        for industry in industries:
            self.file_storage.create_directory(f"{self.templates_dir}/{industry}")

    def _get_hierarchical_template_path(
        self, template_id: str, category: TemplateCategory | None = None
    ) -> str:
        """
        Get hierarchical file path for ODCSTemplate.

        :param template_id: Template identifier
        :param category: Template category for hierarchical organization
        :returns: Template file path
        """
        if category:
            industry = category.industry or "custom"
            use_case = category.use_case.replace(" ", "_").lower()

            # Handle both enum and string values for complexity_level
            if isinstance(category.complexity_level, ComplexityLevel):
                complexity = category.complexity_level.value
            else:
                complexity = str(category.complexity_level)

            return f"{self.templates_dir}/{industry}/{use_case}/{complexity}/{template_id}.json"

        return f"{self.templates_dir}/custom/general/beginner/{template_id}.json"

    def _get_template_path(self, template_id: str, category: str | None = None) -> str:
        """
        Get the file path for a legacy template (backward compatibility).

        :param template_id: Template identifier
        :param category: Optional category for organization
        :returns: Template file path
        """
        if category:
            return f"{self.templates_dir}/{category}/{template_id}.json"
        return f"{self.templates_dir}/{template_id}.json"

    def _load_category_index(self) -> dict[str, Any]:
        """Load category index for efficient filtering."""
        try:
            if self.file_storage.exists(self.category_index_file):
                content = self.file_storage.read_text(self.category_index_file)
                loaded_index = json.loads(content)
                # Ensure all required keys exist
                default_index = {
                    "by_industry": {},
                    "by_use_case": {},
                    "by_complexity": {},
                    "by_tags": {},
                }
                # Merge loaded index with defaults to ensure all keys exist
                for key in default_index:
                    if key not in loaded_index:
                        loaded_index[key] = default_index[key]
                return loaded_index
            return {
                "by_industry": {},
                "by_use_case": {},
                "by_complexity": {},
                "by_tags": {},
            }
        except Exception as exc:
            logger.error("Failed to load category index: %s", exc)
            return {
                "by_industry": {},
                "by_use_case": {},
                "by_complexity": {},
                "by_tags": {},
            }

    def _save_category_index(self, index: dict[str, Any]) -> None:
        """Save category index."""
        try:
            content = json.dumps(index, indent=2, default=str)
            self.file_storage.write_text(self.category_index_file, content)
        except Exception as exc:
            logger.error("Failed to save category index: %s", exc)
            raise StorageError(f"Failed to save category index: {exc}") from exc

    def _update_category_index(self, template: Template | ODCSTemplate) -> None:
        """Update category index with template information."""
        index = self._load_category_index()

        if isinstance(template, ODCSTemplate):
            # Update index for ODCSTemplate
            template_info = {
                "id": template.id,
                "name": template.name,
                "popularity_score": template.get_popularity_score(),
            }

            # Index by industry
            industry = template.category.industry or "custom"
            if industry not in index["by_industry"]:
                index["by_industry"][industry] = []

            # Remove existing entry if present
            index["by_industry"][industry] = [
                t for t in index["by_industry"][industry] if t["id"] != template.id
            ]
            index["by_industry"][industry].append(template_info)

            # Index by use case
            use_case = template.category.use_case
            if use_case not in index["by_use_case"]:
                index["by_use_case"][use_case] = []

            index["by_use_case"][use_case] = [
                t for t in index["by_use_case"][use_case] if t["id"] != template.id
            ]
            index["by_use_case"][use_case].append(template_info)

            # Index by complexity
            if isinstance(template.category.complexity_level, ComplexityLevel):
                complexity = template.category.complexity_level.value
            else:
                complexity = str(template.category.complexity_level)

            if complexity not in index["by_complexity"]:
                index["by_complexity"][complexity] = []

            index["by_complexity"][complexity] = [
                t for t in index["by_complexity"][complexity] if t["id"] != template.id
            ]
            index["by_complexity"][complexity].append(template_info)

            # Index by tags
            for tag in template.category.tags:
                if tag not in index["by_tags"]:
                    index["by_tags"][tag] = []

                index["by_tags"][tag] = [
                    t for t in index["by_tags"][tag] if t["id"] != template.id
                ]
                index["by_tags"][tag].append(template_info)

        self._save_category_index(index)

    def _load_metadata(self) -> dict[str, Any]:
        """Load templates metadata."""
        try:
            if self.file_storage.exists(self.metadata_file):
                content = self.file_storage.read_text(self.metadata_file)
                return json.loads(content)
            return {}
        except Exception as exc:
            logger.error("Failed to load template metadata: %s", exc)
            return {}

    def _save_metadata(self, metadata: dict[str, Any]) -> None:
        """Save templates metadata."""
        try:
            content = json.dumps(metadata, indent=2, default=str)
            self.file_storage.write_text(self.metadata_file, content)
        except Exception as exc:
            logger.error("Failed to save template metadata: %s", exc)
            raise StorageError(f"Failed to save template metadata: {exc}") from exc

    def _update_template_metadata(self, template: Template | ODCSTemplate) -> None:
        """Update metadata for a template (supports both legacy and new models)."""
        metadata = self._load_metadata()

        if isinstance(template, ODCSTemplate):
            template_metadata = {
                "id": template.id,
                "name": template.name,
                "description": template.description,
                "category": template.category.model_dump(),
                "version": template.version,
                "created_by": template.created_by,
                "created_at": template.created_at.isoformat(),
                "updated_at": (
                    template.updated_at.isoformat() if template.updated_at else None
                ),
                "is_custom": template.is_custom,
                "base_template_id": template.base_template_id,
                "usage_metrics": template.usage_metrics.model_dump(),
                "file_path": self._get_hierarchical_template_path(
                    template.id, template.category
                ),
                "template_type": "ODCSTemplate",
            }
        else:
            # Legacy Template support
            template_metadata = {
                "id": template.id,
                "name": template.name,
                "description": template.description,
                "category": template.category,
                "industry": template.industry,
                "use_case": template.use_case,
                "created_by": template.created_by,
                "created_at": template.created_at,
                "updated_at": datetime.now().isoformat(),
                "file_path": self._get_template_path(template.id, template.category),
                "template_type": "Template",
            }

        metadata[template.id] = template_metadata
        self._save_metadata(metadata)

        # Update category index
        self._update_category_index(template)

    def _generate_template_id(self, name: str, category: str) -> str:
        """
        Generate a unique template ID from name and category.

        Args:
            name: Template name
            category: Template category

        Returns:
            Generated template ID
        """
        # Clean name for use in ID
        clean_name = re.sub(r"[^a-zA-Z0-9_-]", "_", name.lower())
        clean_name = re.sub(r"_+", "_", clean_name).strip("_")

        # Create base ID
        base_id = f"{category}_{clean_name}"

        # Check if ID already exists and add suffix if needed
        counter = 1
        template_id = base_id

        while self._template_exists(template_id):
            template_id = f"{base_id}_{counter}"
            counter += 1

        return template_id

    def _template_exists(self, template_id: str) -> bool:
        """Check if a template exists by ID."""
        metadata = self._load_metadata()
        if template_id in metadata:
            file_path = metadata[template_id].get("file_path")
            if file_path and self.file_storage.exists(file_path):
                return True

        # Also check direct file existence in case metadata is out of sync
        for category in [
            "finance",
            "healthcare",
            "retail",
            "manufacturing",
            "technology",
            "government",
            "education",
            "custom",
        ]:
            file_path = self._get_template_path(template_id, category)
            if self.file_storage.exists(file_path):
                return True

        # Check root templates directory
        file_path = self._get_template_path(template_id)
        return self.file_storage.exists(file_path)

    def save_template(self, template: Template | ODCSTemplate) -> str:
        """
        Save a template to local storage (supports both legacy and ODCSTemplate).

        :param template: The template to save
        :returns: Template ID
        :raises StorageError: If save operation fails
        """
        if not isinstance(template, (Template, ODCSTemplate)):
            raise StorageError("Template must be a Template or ODCSTemplate instance")

        try:
            # Handle ODCSTemplate
            if isinstance(template, ODCSTemplate):
                return self._save_odcs_template(template)

            # Handle legacy Template
            return self._save_legacy_template(template)

        except Exception as exc:
            logger.error("Failed to save template %s: %s", template.id, exc)
            raise StorageError(f"Failed to save template {template.id}: {exc}") from exc

    def _save_odcs_template(self, template: ODCSTemplate) -> str:
        """Save ODCSTemplate with hierarchical organization."""
        # Validate required fields
        if not template.name:
            raise StorageError("Template name is required")
        if not template.category.name:
            raise StorageError("Template category name is required")
        if not template.category.use_case:
            raise StorageError("Template use_case is required")
        if not template.content:
            raise StorageError("Template content is required")

        # Generate ID if not provided
        if not template.id:
            template.id = self._generate_odcs_template_id(template)

        # Serialize template
        template_dict = template.model_dump()
        content = json.dumps(template_dict, indent=2, default=str)

        # Save to hierarchical directory structure
        file_path = self._get_hierarchical_template_path(template.id, template.category)
        self.file_storage.write_text(file_path, content)

        # Update metadata and index
        self._update_template_metadata(template)

        logger.info("Saved ODCSTemplate %s to %s", template.id, file_path)
        return template.id

    def _save_legacy_template(self, template: Template) -> str:
        """Save legacy Template with backward compatibility."""
        # Generate ID if not provided or empty
        if not template.id:
            template.id = self._generate_template_id(template.name, template.category)

        # Validate required fields
        if not template.name:
            raise StorageError("Template name is required")
        if not template.category:
            raise StorageError("Template category is required")
        if not template.use_case:
            raise StorageError("Template use_case is required")
        if not template.template_data:
            raise StorageError("Template data is required")

        # Set timestamps if not provided
        if not template.created_at:
            template.created_at = datetime.now().isoformat()

        if not template.created_by:
            template.created_by = "system"

        # Serialize template
        template_dict = template.model_dump()
        content = json.dumps(template_dict, indent=2, default=str)

        # Save to appropriate category directory
        file_path = self._get_template_path(template.id, template.category)
        self.file_storage.write_text(file_path, content)

        # Update metadata
        self._update_template_metadata(template)

        logger.info("Saved legacy Template %s to %s", template.id, file_path)
        return template.id

    def _generate_odcs_template_id(self, template: ODCSTemplate) -> str:
        """Generate unique ID for ODCSTemplate."""
        import re

        # Clean name and category components
        clean_name = re.sub(r"[^a-zA-Z0-9_-]", "_", template.name.lower())
        clean_industry = re.sub(
            r"[^a-zA-Z0-9_-]", "_", (template.category.industry or "custom").lower()
        )
        clean_use_case = re.sub(
            r"[^a-zA-Z0-9_-]", "_", template.category.use_case.lower()
        )

        # Handle both enum and string values for complexity_level
        if isinstance(template.category.complexity_level, ComplexityLevel):
            complexity = template.category.complexity_level.value
        else:
            complexity = str(template.category.complexity_level)

        # Create base ID with hierarchical components
        base_id = f"{clean_industry}_{clean_use_case}_{complexity}_{clean_name}"

        # Clean up multiple underscores
        base_id = re.sub(r"_+", "_", base_id).strip("_")

        # Ensure uniqueness
        counter = 1
        template_id = base_id

        while self._template_exists(template_id):
            template_id = f"{base_id}_{counter}"
            counter += 1

        return template_id

    def load_template(self, template_id: str) -> Template | ODCSTemplate:
        """
        Load a template from local storage (returns appropriate type).

        :param template_id: Unique identifier for the template
        :returns: The loaded template (Template or ODCSTemplate)
        :raises TemplateNotFoundError: If template not found
        :raises StorageError: If load operation fails
        """
        if not template_id or not isinstance(template_id, str):
            raise StorageError("Template ID must be a non-empty string")

        try:
            # First try to find template using metadata
            metadata = self._load_metadata()
            if template_id in metadata:
                template_meta = metadata[template_id]
                file_path = template_meta.get("file_path")
                template_type = template_meta.get("template_type", "Template")

                if file_path and self.file_storage.exists(file_path):
                    content = self.file_storage.read_text(file_path)
                    template_dict = json.loads(content)

                    if template_type == "ODCSTemplate":
                        template = ODCSTemplate(**template_dict)
                    else:
                        template = Template(**template_dict)

                    logger.info(
                        "Loaded %s %s from %s", template_type, template_id, file_path
                    )
                    return template

            # Fallback: search in hierarchical directories for ODCSTemplate
            template = self._search_hierarchical_template(template_id)
            if template:
                # Update metadata for future lookups
                self._update_template_metadata(template)
                return template

            # Fallback: search in legacy category directories
            template = self._search_legacy_template(template_id)
            if template:
                # Update metadata for future lookups
                self._update_template_metadata(template)
                return template

            raise TemplateNotFoundError(f"Template not found: {template_id}")

        except TemplateNotFoundError:
            raise
        except Exception as exc:
            logger.error("Failed to load template %s: %s", template_id, exc)
            raise StorageError(f"Failed to load template {template_id}: {exc}") from exc

    def _search_hierarchical_template(self, template_id: str) -> ODCSTemplate | None:
        """Search for ODCSTemplate in hierarchical directory structure."""
        industries = [
            "finance",
            "healthcare",
            "retail",
            "manufacturing",
            "technology",
            "government",
            "education",
            "custom",
        ]
        use_cases = [
            "batch_processing",
            "real_time_streaming",
            "data_lake_ingestion",
            "api_integration",
            "file_processing",
            "database_sync",
            "analytics_pipeline",
            "general",
        ]
        complexity_levels = ["beginner", "intermediate", "advanced"]

        for industry in industries:
            for use_case in use_cases:
                for complexity in complexity_levels:
                    file_path = f"{self.templates_dir}/{industry}/{use_case}/{complexity}/{template_id}.json"
                    if self.file_storage.exists(file_path):
                        try:
                            content = self.file_storage.read_text(file_path)
                            template_dict = json.loads(content)
                            template = ODCSTemplate(**template_dict)
                            logger.info(
                                "Found ODCSTemplate %s in hierarchical structure",
                                template_id,
                            )
                            return template
                        except Exception as exc:
                            logger.warning(
                                "Failed to load template from %s: %s", file_path, exc
                            )
                            continue

        return None

    def _search_legacy_template(self, template_id: str) -> Template | None:
        """Search for legacy Template in category directories."""
        categories = [
            "finance",
            "healthcare",
            "retail",
            "manufacturing",
            "technology",
            "government",
            "education",
            "custom",
        ]

        for category in categories:
            file_path = self._get_template_path(template_id, category)
            if self.file_storage.exists(file_path):
                try:
                    content = self.file_storage.read_text(file_path)
                    template_dict = json.loads(content)
                    template = Template(**template_dict)
                    logger.info(
                        "Found legacy Template %s in category %s", template_id, category
                    )
                    return template
                except Exception as exc:
                    logger.warning(
                        "Failed to load template from %s: %s", file_path, exc
                    )
                    continue

        # Final fallback: check root directory
        file_path = self._get_template_path(template_id)
        if self.file_storage.exists(file_path):
            try:
                content = self.file_storage.read_text(file_path)
                template_dict = json.loads(content)
                template = Template(**template_dict)
                logger.info("Found legacy Template %s in root directory", template_id)
                return template
            except Exception as exc:
                logger.warning("Failed to load template from %s: %s", file_path, exc)

        return None

    def list_templates(
        self,
        category: str | None = None,
        industry: str | None = None,
        use_case: str | None = None,
        complexity_level: ComplexityLevel | None = None,
        tags: list[str] | None = None,
        template_type: str | None = None,
    ) -> list[Template | ODCSTemplate]:
        """
        List templates with enhanced filtering capabilities.

        :param category: Legacy category filter (for backward compatibility)
        :param industry: Industry filter
        :param use_case: Use case filter
        :param complexity_level: Complexity level filter
        :param tags: Tags filter (templates must have all specified tags)
        :param template_type: Filter by template type ("Template", "ODCSTemplate", or None for all)
        :returns: List of matching templates
        :raises StorageError: If listing operation fails
        """
        try:
            templates = []

            # Use category index for efficient filtering when possible
            if industry or use_case or complexity_level or tags:
                templates = self._list_templates_with_index(
                    industry, use_case, complexity_level, tags, template_type
                )
            else:
                # Fallback to full scan
                templates = self._list_all_templates(category, template_type)

            # Sort templates by popularity and name
            templates.sort(
                key=lambda t: (-getattr(t, "get_popularity_score", lambda: 0)(), t.name)
            )

            logger.info("Listed %d templates with filters", len(templates))
            return templates

        except Exception as exc:
            logger.error("Failed to list templates: %s", exc)
            raise StorageError(f"Failed to list templates: {exc}") from exc

    def _list_templates_with_index(
        self,
        industry: str | None,
        use_case: str | None,
        complexity_level: ComplexityLevel | None,
        tags: list[str] | None,
        template_type: str | None,
    ) -> list[Template | ODCSTemplate]:
        """Use category index for efficient template filtering."""
        index = self._load_category_index()
        candidate_ids = set()

        # Get candidates from each filter
        if industry:
            industry_templates = index["by_industry"].get(industry, [])
            if not candidate_ids:
                candidate_ids = {t["id"] for t in industry_templates}
            else:
                candidate_ids &= {t["id"] for t in industry_templates}

        if use_case:
            use_case_templates = index["by_use_case"].get(use_case, [])
            if not candidate_ids:
                candidate_ids = {t["id"] for t in use_case_templates}
            else:
                candidate_ids &= {t["id"] for t in use_case_templates}

        if complexity_level:
            complexity_templates = index["by_complexity"].get(
                complexity_level.value, []
            )
            if not candidate_ids:
                candidate_ids = {t["id"] for t in complexity_templates}
            else:
                candidate_ids &= {t["id"] for t in complexity_templates}

        if tags:
            for tag in tags:
                tag_templates = index["by_tags"].get(tag, [])
                if not candidate_ids:
                    candidate_ids = {t["id"] for t in tag_templates}
                else:
                    candidate_ids &= {t["id"] for t in tag_templates}

        # Load candidate templates
        templates = []
        for template_id in candidate_ids:
            try:
                template = self.load_template(template_id)

                # Apply template type filter
                if template_type:
                    if template_type == "ODCSTemplate" and not isinstance(
                        template, ODCSTemplate
                    ):
                        continue
                    if template_type == "Template" and not isinstance(
                        template, Template
                    ):
                        continue

                templates.append(template)
            except Exception as exc:
                logger.warning("Failed to load template %s: %s", template_id, exc)
                continue

        return templates

    def _list_all_templates(
        self, category: str | None = None, template_type: str | None = None
    ) -> list[Template | ODCSTemplate]:
        """List all templates with full directory scan."""
        templates = []

        # Scan hierarchical directories for ODCSTemplate
        if not template_type or template_type == "ODCSTemplate":
            templates.extend(self._scan_hierarchical_templates())

        # Scan legacy directories for Template
        if not template_type or template_type == "Template":
            templates.extend(self._scan_legacy_templates(category))

        return templates

    def _scan_hierarchical_templates(self) -> list[ODCSTemplate]:
        """Scan hierarchical directory structure for ODCSTemplate instances."""
        templates = []
        industries = [
            "finance",
            "healthcare",
            "retail",
            "manufacturing",
            "technology",
            "government",
            "education",
            "custom",
        ]
        use_cases = [
            "batch_processing",
            "real_time_streaming",
            "data_lake_ingestion",
            "api_integration",
            "file_processing",
            "database_sync",
            "analytics_pipeline",
            "general",
        ]
        complexity_levels = ["beginner", "intermediate", "advanced"]

        for industry in industries:
            for use_case in use_cases:
                for complexity in complexity_levels:
                    dir_path = (
                        f"{self.templates_dir}/{industry}/{use_case}/{complexity}"
                    )
                    try:
                        template_files = self.file_storage.list_files(
                            dir_path, "*.json"
                        )
                        for file_path in template_files:
                            try:
                                filename = Path(file_path).name
                                template_id = filename.rsplit(".", 1)[0]
                                template = self.load_template(template_id)
                                if isinstance(template, ODCSTemplate):
                                    templates.append(template)
                            except Exception as exc:
                                logger.warning(
                                    "Failed to load template from %s: %s",
                                    file_path,
                                    exc,
                                )
                                continue
                    except StorageError:
                        # Directory might not exist
                        continue

        return templates

    def _scan_legacy_templates(self, category: str | None = None) -> list[Template]:
        """Scan legacy directory structure for Template instances."""
        templates = []

        if category:
            # Scan specific category directory
            category_dirs = [category]
        else:
            # Scan all category directories
            category_dirs = [
                "finance",
                "healthcare",
                "retail",
                "manufacturing",
                "technology",
                "government",
                "education",
                "custom",
            ]

        for cat in category_dirs:
            cat_dir = f"{self.templates_dir}/{cat}"
            try:
                template_files = self.file_storage.list_files(cat_dir, "*.json")
                for file_path in template_files:
                    try:
                        filename = Path(file_path).name
                        template_id = filename.rsplit(".", 1)[0]
                        template = self.load_template(template_id)
                        if isinstance(template, Template):
                            templates.append(template)
                    except Exception as exc:
                        logger.warning(
                            "Failed to load template from %s: %s", file_path, exc
                        )
                        continue
            except StorageError:
                # Category directory might not exist
                continue

        # Also check root templates directory
        try:
            root_files = self.file_storage.list_files(self.templates_dir, "*.json")
            # Filter out metadata and index files
            root_files = [
                f
                for f in root_files
                if not f.endswith(("metadata.json", "category_index.json"))
            ]
            for file_path in root_files:
                try:
                    filename = Path(file_path).name
                    template_id = filename.rsplit(".", 1)[0]
                    template = self.load_template(template_id)
                    if isinstance(template, Template):
                        templates.append(template)
                except Exception as exc:
                    logger.warning(
                        "Failed to load template from %s: %s", file_path, exc
                    )
                    continue
        except StorageError:
            pass

        return templates

    def search_templates(
        self,
        query: str,
        industry_filter: str | None = None,
        complexity_filter: ComplexityLevel | None = None,
        tags_filter: list[str] | None = None,
    ) -> list[SearchResult]:
        """
        Search templates with enhanced filtering and relevance scoring.

        :param query: Search query string
        :param industry_filter: Optional industry filter
        :param complexity_filter: Optional complexity level filter
        :param tags_filter: Optional tags filter
        :returns: List of search results ordered by relevance
        :raises StorageError: If search operation fails
        """
        if not query or not isinstance(query, str):
            raise StorageError("Search query must be a non-empty string")

        try:
            query_lower = query.lower().strip()
            if not query_lower:
                return []

            search_results = []

            # Get filtered templates
            all_templates = self.list_templates(
                industry=industry_filter,
                complexity_level=complexity_filter,
                tags=tags_filter,
            )

            for template in all_templates:
                relevance_score = 0.0
                matched_content = []

                # Search in template name (highest weight)
                if query_lower in template.name.lower():
                    relevance_score += 10.0
                    matched_content.append(f"Name: {template.name}")

                # Search in description (high weight)
                if template.description and query_lower in template.description.lower():
                    relevance_score += 8.0
                    matched_content.append(f"Description: {template.description}")

                # Enhanced search for ODCSTemplate
                if isinstance(template, ODCSTemplate):
                    # Search in use case (medium weight)
                    if query_lower in template.category.use_case.lower():
                        relevance_score += 6.0
                        matched_content.append(
                            f"Use Case: {template.category.use_case}"
                        )

                    # Search in category name (medium weight)
                    if query_lower in template.category.name.lower():
                        relevance_score += 5.0
                        matched_content.append(f"Category: {template.category.name}")

                    # Search in industry (medium weight)
                    if (
                        template.category.industry
                        and query_lower in template.category.industry.lower()
                    ):
                        relevance_score += 5.0
                        matched_content.append(
                            f"Industry: {template.category.industry}"
                        )

                    # Search in tags (medium weight)
                    matching_tags = [
                        tag
                        for tag in template.category.tags
                        if query_lower in tag.lower()
                    ]
                    if matching_tags:
                        relevance_score += 4.0 * len(matching_tags)
                        matched_content.append(f"Tags: {', '.join(matching_tags)}")

                    # Search in template content (lower weight)
                    template_data_str = json.dumps(
                        template.content, default=str
                    ).lower()
                    if query_lower in template_data_str:
                        relevance_score += 2.0
                        matched_content.append("Template Content: [content match]")

                    # Boost for popularity
                    popularity_boost = template.get_popularity_score() / 100.0
                    relevance_score += popularity_boost

                else:
                    # Legacy Template search
                    if query_lower in template.use_case.lower():
                        relevance_score += 6.0
                        matched_content.append(f"Use Case: {template.use_case}")

                    if query_lower in template.category.lower():
                        relevance_score += 5.0
                        matched_content.append(f"Category: {template.category}")

                    if template.industry and query_lower in template.industry.lower():
                        relevance_score += 5.0
                        matched_content.append(f"Industry: {template.industry}")

                    template_data_str = json.dumps(
                        template.template_data, default=str
                    ).lower()
                    if query_lower in template_data_str:
                        relevance_score += 2.0
                        matched_content.append("Template Data: [content match]")

                # Boost score for exact matches
                exact_matches = [
                    template.name.lower() == query_lower,
                ]

                if isinstance(template, ODCSTemplate):
                    exact_matches.extend(
                        [
                            template.category.name.lower() == query_lower,
                            template.category.use_case.lower() == query_lower,
                            template.category.industry
                            and template.category.industry.lower() == query_lower,
                            query_lower
                            in [tag.lower() for tag in template.category.tags],
                        ]
                    )
                else:
                    exact_matches.extend(
                        [
                            template.category.lower() == query_lower,
                            template.use_case.lower() == query_lower,
                            template.industry
                            and template.industry.lower() == query_lower,
                        ]
                    )

                if any(exact_matches):
                    relevance_score *= 2.0

                # Create search result if there's a match
                if relevance_score > 0:
                    content = f"Template: {template.name}\n" + "\n".join(
                        matched_content
                    )

                    # Determine section based on template type
                    if isinstance(template, ODCSTemplate):
                        section = f"{template.category.industry or 'custom'}/{template.category.use_case}"
                    else:
                        section = template.category

                    search_result = SearchResult(
                        content=content,
                        relevance_score=relevance_score,
                        source=f"template:{template.id}",
                        section=section,
                    )
                    search_results.append(search_result)

            # Sort by relevance score (descending)
            search_results.sort(key=lambda r: r.relevance_score, reverse=True)

            logger.info(
                "Found %d search results for query: %s", len(search_results), query
            )
            return search_results

        except Exception as exc:
            logger.error("Failed to search templates with query '%s': %s", query, exc)
            raise StorageError(f"Failed to search templates: {exc}") from exc

    def delete_template(self, template_id: str) -> None:
        """
        Delete a template from local storage (supports both template types).

        :param template_id: Unique identifier for the template
        :raises TemplateNotFoundError: If template not found
        :raises StorageError: If delete operation fails
        """
        if not template_id or not isinstance(template_id, str):
            raise StorageError("Template ID must be a non-empty string")

        try:
            # Find and delete template file
            found = False
            metadata = self._load_metadata()

            # Try metadata first
            if template_id in metadata:
                template_meta = metadata[template_id]
                file_path = template_meta.get("file_path")
                if file_path and self.file_storage.exists(file_path):
                    self.file_storage.delete(file_path)
                    found = True
                    logger.info("Deleted template file: %s", file_path)

                    # Remove from category index
                    self._remove_from_category_index(template_id, template_meta)

            # Fallback: search in hierarchical directories
            if not found:
                template = self._search_hierarchical_template(template_id)
                if template:
                    file_path = self._get_hierarchical_template_path(
                        template_id, template.category
                    )
                    if self.file_storage.exists(file_path):
                        self.file_storage.delete(file_path)
                        found = True
                        logger.info("Deleted template file: %s", file_path)

                        # Remove from category index
                        self._remove_from_category_index(
                            template_id, {"template_type": "ODCSTemplate"}
                        )

            # Fallback: search in legacy category directories
            if not found:
                template = self._search_legacy_template(template_id)
                if template:
                    file_path = self._get_template_path(template_id, template.category)
                    if self.file_storage.exists(file_path):
                        self.file_storage.delete(file_path)
                        found = True
                        logger.info("Deleted template file: %s", file_path)

            if not found:
                raise TemplateNotFoundError(f"Template not found: {template_id}")

            # Remove from metadata
            if template_id in metadata:
                del metadata[template_id]
                self._save_metadata(metadata)
                logger.info("Removed template %s from metadata", template_id)

        except TemplateNotFoundError:
            raise
        except Exception as exc:
            logger.error("Failed to delete template %s: %s", template_id, exc)
            raise StorageError(
                f"Failed to delete template {template_id}: {exc}"
            ) from exc

    def _remove_from_category_index(
        self, template_id: str, template_meta: dict[str, Any]
    ) -> None:
        """Remove template from category index."""
        try:
            index = self._load_category_index()

            # Remove from all index categories
            for category_type in [
                "by_industry",
                "by_use_case",
                "by_complexity",
                "by_tags",
            ]:
                for category_name, templates in index[category_type].items():
                    index[category_type][category_name] = [
                        t for t in templates if t["id"] != template_id
                    ]

            self._save_category_index(index)
        except Exception as exc:
            logger.warning(
                "Failed to remove template %s from category index: %s", template_id, exc
            )

    def get_template_statistics(self) -> dict[str, Any]:
        """Get comprehensive template storage statistics."""
        try:
            metadata = self._load_metadata()
            index = self._load_category_index()

            stats = {
                "total_templates": len(metadata),
                "template_types": {"ODCSTemplate": 0, "Template": 0},
                "by_industry": {},
                "by_complexity": {},
                "by_use_case": {},
                "popular_templates": [],
                "recent_templates": [],
            }

            # Count by template type
            for template_meta in metadata.values():
                template_type = template_meta.get("template_type", "Template")
                stats["template_types"][template_type] += 1

            # Get statistics from index
            for industry, templates in index["by_industry"].items():
                stats["by_industry"][industry] = len(templates)

            for complexity, templates in index["by_complexity"].items():
                stats["by_complexity"][complexity] = len(templates)

            for use_case, templates in index["by_use_case"].items():
                stats["by_use_case"][use_case] = len(templates)

            # Get popular templates (top 5)
            all_templates = []
            for templates in index["by_industry"].values():
                all_templates.extend(templates)

            # Remove duplicates and sort by popularity
            unique_templates = {t["id"]: t for t in all_templates}.values()
            popular = sorted(
                unique_templates,
                key=lambda t: t.get("popularity_score", 0),
                reverse=True,
            )[:5]
            stats["popular_templates"] = [
                {"id": t["id"], "name": t["name"]} for t in popular
            ]

            # Get recent templates (top 5) - handle None values properly
            recent_templates = []
            for template_meta in metadata.values():
                updated_at = template_meta.get("updated_at")
                created_at = template_meta.get("created_at", "")
                # Use created_at if updated_at is None
                sort_key = updated_at if updated_at is not None else created_at
                recent_templates.append((sort_key, template_meta))

            # Sort by timestamp (most recent first)
            recent_templates.sort(key=lambda x: x[0] or "", reverse=True)
            stats["recent_templates"] = [
                {"id": t[1]["id"], "name": t[1]["name"]} for t in recent_templates[:5]
            ]

            return stats

        except Exception as exc:
            logger.error("Failed to get template statistics: %s", exc)
            return {"error": str(exc)}

    def cleanup_orphaned_files(self) -> dict[str, int]:
        """Clean up orphaned template files and inconsistent metadata."""
        try:
            metadata = self._load_metadata()
            cleanup_stats = {
                "orphaned_files_removed": 0,
                "invalid_metadata_removed": 0,
                "missing_files_fixed": 0,
            }

            # Find orphaned files (files without metadata entries)
            all_template_files = set()

            # Scan all directories for template files
            industries = [
                "finance",
                "healthcare",
                "retail",
                "manufacturing",
                "technology",
                "government",
                "education",
                "custom",
            ]
            use_cases = [
                "batch_processing",
                "real_time_streaming",
                "data_lake_ingestion",
                "api_integration",
                "file_processing",
                "database_sync",
                "analytics_pipeline",
                "general",
            ]
            complexity_levels = ["beginner", "intermediate", "advanced"]

            # Scan hierarchical structure
            for industry in industries:
                for use_case in use_cases:
                    for complexity in complexity_levels:
                        dir_path = (
                            f"{self.templates_dir}/{industry}/{use_case}/{complexity}"
                        )
                        try:
                            files = self.file_storage.list_files(dir_path, "*.json")
                            for file_path in files:
                                filename = Path(file_path).name
                                template_id = filename.rsplit(".", 1)[0]
                                all_template_files.add(template_id)
                        except StorageError:
                            continue

            # Scan legacy structure
            for industry in industries:
                try:
                    files = self.file_storage.list_files(
                        f"{self.templates_dir}/{industry}", "*.json"
                    )
                    for file_path in files:
                        filename = Path(file_path).name
                        template_id = filename.rsplit(".", 1)[0]
                        all_template_files.add(template_id)
                except StorageError:
                    continue

            # Check for orphaned files
            metadata_ids = set(metadata.keys())
            orphaned_files = all_template_files - metadata_ids

            for template_id in orphaned_files:
                try:
                    # Try to load and re-index the template
                    template = self.load_template(template_id)
                    self._update_template_metadata(template)
                    cleanup_stats["missing_files_fixed"] += 1
                except Exception:
                    # If we can't load it, it's truly orphaned - remove it
                    try:
                        self.delete_template(template_id)
                        cleanup_stats["orphaned_files_removed"] += 1
                    except Exception:
                        pass

            # Check for invalid metadata entries
            invalid_metadata = []
            for template_id, template_meta in metadata.items():
                file_path = template_meta.get("file_path")
                if file_path and not self.file_storage.exists(file_path):
                    invalid_metadata.append(template_id)

            # Remove invalid metadata entries
            for template_id in invalid_metadata:
                del metadata[template_id]
                cleanup_stats["invalid_metadata_removed"] += 1

            if invalid_metadata:
                self._save_metadata(metadata)

            logger.info("Cleanup completed: %s", cleanup_stats)
            return cleanup_stats

        except Exception as exc:
            logger.error("Failed to cleanup orphaned files: %s", exc)
            return {"error": str(exc)}


__all__ = ["LocalTemplateStorage"]
