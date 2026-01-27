"""
Template manager for ODCS Agent template operations.

Provides comprehensive template management with CRUD operations, validation,
categorization, and usage tracking capabilities.
"""

import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Any, Optional

from ..models.base import ValidationResult
from ..models.odcs_models import DataContract
from ..storage.base import TemplateStorage, StorageError, TemplateNotFoundError
from .models import (
    ODCSTemplate, 
    TemplateCategory, 
    ComplexityLevel, 
    TemplateValidationResult,
    UsageMetrics
)

logger = logging.getLogger(__name__)


class TemplateManager:
    """Manages ODCS templates with enhanced categorization and validation."""
    
    def __init__(self, storage: TemplateStorage):
        """Initialize template manager with storage backend."""
        self.storage = storage
        self._category_cache: dict[str, list[ODCSTemplate]] = {}
        self._popularity_cache: dict[str, float] = {}
        
        logger.info("TemplateManager initialized with storage: %s", type(storage).__name__)
    
    def create_template(
        self,
        name: str,
        description: str,
        category: TemplateCategory,
        content: dict[str, Any],
        created_by: str = "system",
        template_id: Optional[str] = None
    ) -> ODCSTemplate:
        """Create a new ODCS template."""
        if template_id is None:
            template_id = self._generate_template_id(name, category.name)
        
        template = ODCSTemplate(
            id=template_id,
            name=name,
            description=description,
            category=category,
            content=content,
            created_by=created_by
        )
        
        # Validate template before saving
        validation_result = self.validate_template(template)
        if not validation_result.is_valid:
            raise ValueError(f"Template validation failed: {validation_result.get_error_summary()}")
        
        # Save template using storage
        self._save_template_to_storage(template)
        
        # Clear relevant caches
        self._clear_category_cache(category.name)
        
        logger.info("Created template: %s (%s)", template.name, template.id)
        return template
    
    def get_template(self, template_id: str) -> ODCSTemplate:
        """Retrieve template by ID."""
        try:
            # Try to load from storage first
            legacy_template = self.storage.load_template(template_id)
            
            # Convert legacy template to ODCSTemplate if needed
            if isinstance(legacy_template, ODCSTemplate):
                return legacy_template
            else:
                # Convert from legacy Template model
                return self._convert_legacy_template(legacy_template)
                
        except TemplateNotFoundError:
            raise
        except Exception as exc:
            logger.error("Failed to get template %s: %s", template_id, exc)
            raise StorageError(f"Failed to retrieve template {template_id}: {exc}") from exc
    
    def update_template(
        self,
        template_id: str,
        updates: dict[str, Any]
    ) -> ODCSTemplate:
        """Update an existing template."""
        template = self.get_template(template_id)
        
        # Apply updates
        for field, value in updates.items():
            if hasattr(template, field):
                setattr(template, field, value)
        
        template.updated_at = datetime.now()
        
        # Validate updated template
        validation_result = self.validate_template(template)
        if not validation_result.is_valid:
            raise ValueError(f"Template validation failed: {validation_result.get_error_summary()}")
        
        # Save updated template
        self._save_template_to_storage(template)
        
        # Clear caches
        self._clear_category_cache(template.category.name)
        
        logger.info("Updated template: %s", template_id)
        return template
    
    def delete_template(self, template_id: str) -> None:
        """Delete a template."""
        template = self.get_template(template_id)
        
        # Delete from storage
        self.storage.delete_template(template_id)
        
        # Clear caches
        self._clear_category_cache(template.category.name)
        
        logger.info("Deleted template: %s", template_id)
    
    def get_templates_by_category(
        self,
        category_name: Optional[str] = None,
        industry: Optional[str] = None,
        complexity_level: Optional[ComplexityLevel] = None,
        use_cache: bool = True
    ) -> list[ODCSTemplate]:
        """Retrieve templates filtered by category criteria."""
        cache_key = f"{category_name}:{industry}:{complexity_level}"
        
        if use_cache and cache_key in self._category_cache:
            return self._category_cache[cache_key]
        
        try:
            # Get all templates from storage
            legacy_templates = self.storage.list_templates(
                category=category_name,
                industry=industry
            )
            
            # Convert to ODCSTemplate and apply additional filtering
            templates = []
            for legacy_template in legacy_templates:
                if isinstance(legacy_template, ODCSTemplate):
                    template = legacy_template
                else:
                    template = self._convert_legacy_template(legacy_template)
                
                # Apply complexity level filter
                if complexity_level and template.category.complexity_level != complexity_level:
                    continue
                
                templates.append(template)
            
            # Sort by popularity and name
            templates.sort(key=lambda t: (-t.get_popularity_score(), t.name))
            
            # Cache results
            if use_cache:
                self._category_cache[cache_key] = templates
            
            logger.info("Retrieved %d templates for category filters", len(templates))
            return templates
            
        except Exception as exc:
            logger.error("Failed to get templates by category: %s", exc)
            raise StorageError(f"Failed to retrieve templates: {exc}") from exc
    
    def search_templates(
        self,
        query: str,
        category_filter: Optional[str] = None,
        industry_filter: Optional[str] = None
    ) -> list[ODCSTemplate]:
        """Search templates by query with optional filters."""
        try:
            # Get search results from storage
            search_results = self.storage.search_templates(query)
            
            # Convert to templates and apply filters
            templates = []
            for result in search_results:
                try:
                    # Extract template ID from source
                    if result.source.startswith("template:"):
                        template_id = result.source.split(":", 1)[1]
                        template = self.get_template(template_id)
                        
                        # Apply filters
                        if category_filter and template.category.name != category_filter:
                            continue
                        
                        if industry_filter and template.category.industry != industry_filter:
                            continue
                        
                        templates.append(template)
                        
                except Exception as exc:
                    logger.warning("Failed to process search result %s: %s", result.source, exc)
                    continue
            
            # Remove duplicates and sort by relevance
            seen_ids = set()
            unique_templates = []
            for template in templates:
                if template.id not in seen_ids:
                    unique_templates.append(template)
                    seen_ids.add(template.id)
            
            # Sort by popularity score
            unique_templates.sort(key=lambda t: -t.get_popularity_score())
            
            logger.info("Found %d templates for query: %s", len(unique_templates), query)
            return unique_templates
            
        except Exception as exc:
            logger.error("Failed to search templates: %s", exc)
            raise StorageError(f"Template search failed: {exc}") from exc
    
    def create_custom_template(
        self,
        base_template: ODCSTemplate,
        modifications: dict[str, Any],
        custom_name: Optional[str] = None,
        created_by: str = "user"
    ) -> ODCSTemplate:
        """Create custom template from base template with modifications."""
        # Generate custom template ID
        custom_id = self._generate_custom_template_id(base_template.id)
        
        # Create custom variant
        custom_template = base_template.create_custom_variant(
            new_id=custom_id,
            modifications=modifications,
            created_by=created_by
        )
        
        # Update name if provided
        if custom_name:
            custom_template.name = custom_name
        
        # Validate custom template
        validation_result = self.validate_template(custom_template)
        if not validation_result.is_valid:
            raise ValueError(f"Custom template validation failed: {validation_result.get_error_summary()}")
        
        # Save custom template
        self._save_template_to_storage(custom_template)
        
        # Clear caches
        self._clear_category_cache(custom_template.category.name)
        
        logger.info("Created custom template: %s from base: %s", custom_id, base_template.id)
        return custom_template
    
    def validate_template(self, template: ODCSTemplate) -> TemplateValidationResult:
        """Validate template against ODCS schema and structure requirements."""
        result = TemplateValidationResult(
            is_valid=True,
            template_id=template.id
        )
        
        try:
            # Validate basic template structure
            if not template.content:
                result.add_template_error(
                    "content",
                    "Template content cannot be empty",
                    affects_compliance=True
                )
            
            # Validate ODCS schema compliance
            try:
                # Attempt to create DataContract from template content
                DataContract.model_validate(template.content)
                result.schema_compliance = True
            except Exception as exc:
                result.add_template_error(
                    "content",
                    f"Template does not comply with ODCS schema: {exc}",
                    affects_compliance=True
                )
            
            # Validate category information
            if not template.category.name:
                result.add_template_error(
                    "category.name",
                    "Template category name is required"
                )
            
            if not template.category.use_case:
                result.add_template_error(
                    "category.use_case",
                    "Template use case is required"
                )
            
            # Validate custom template structure preservation
            if template.is_custom and template.base_template_id:
                try:
                    base_template = self.get_template(template.base_template_id)
                    if not self._validate_structure_preservation(base_template, template):
                        result.add_template_error(
                            "content",
                            "Custom template does not preserve base template structure",
                            affects_structure=True
                        )
                except Exception as exc:
                    result.add_template_error(
                        "base_template_id",
                        f"Cannot validate against base template: {exc}",
                        affects_structure=True
                    )
            
            logger.info("Validated template %s: %s", template.id, result.get_error_summary())
            return result
            
        except Exception as exc:
            logger.error("Template validation failed for %s: %s", template.id, exc)
            result.add_template_error(
                "validation",
                f"Validation process failed: {exc}",
                affects_compliance=True
            )
            return result
    
    def record_template_usage(self, template_id: str) -> None:
        """Record usage of a template for analytics."""
        try:
            template = self.get_template(template_id)
            template.record_usage()
            
            # Save updated template
            self._save_template_to_storage(template)
            
            # Update popularity cache
            self._popularity_cache[template_id] = template.get_popularity_score()
            
            logger.info("Recorded usage for template: %s", template_id)
            
        except Exception as exc:
            logger.error("Failed to record usage for template %s: %s", template_id, exc)
    
    def add_template_rating(self, template_id: str, rating: float) -> None:
        """Add user rating for a template."""
        try:
            template = self.get_template(template_id)
            template.add_rating(rating)
            
            # Save updated template
            self._save_template_to_storage(template)
            
            # Update popularity cache
            self._popularity_cache[template_id] = template.get_popularity_score()
            
            logger.info("Added rating %.1f for template: %s", rating, template_id)
            
        except Exception as exc:
            logger.error("Failed to add rating for template %s: %s", template_id, exc)
    
    def get_popular_templates(self, limit: int = 10) -> list[ODCSTemplate]:
        """Get most popular templates."""
        try:
            all_templates = self.get_templates_by_category()
            
            # Sort by popularity score
            popular_templates = sorted(
                all_templates,
                key=lambda t: t.get_popularity_score(),
                reverse=True
            )
            
            return popular_templates[:limit]
            
        except Exception as exc:
            logger.error("Failed to get popular templates: %s", exc)
            return []
    
    def get_recommended_templates(
        self,
        user_context: dict[str, Any],
        limit: int = 5
    ) -> list[ODCSTemplate]:
        """Get recommended templates based on user context."""
        try:
            # Extract context information
            industry = user_context.get("industry")
            experience_level = user_context.get("experience_level", "beginner")
            use_case = user_context.get("use_case")
            
            # Map experience level to complexity
            complexity_mapping = {
                "beginner": ComplexityLevel.BEGINNER,
                "intermediate": ComplexityLevel.INTERMEDIATE,
                "advanced": ComplexityLevel.ADVANCED
            }
            complexity = complexity_mapping.get(experience_level, ComplexityLevel.BEGINNER)
            
            # Get templates matching context
            templates = self.get_templates_by_category(
                industry=industry,
                complexity_level=complexity
            )
            
            # Filter by use case if specified
            if use_case:
                templates = [
                    t for t in templates 
                    if use_case.lower() in t.category.use_case.lower()
                ]
            
            # Sort by popularity and return top results
            templates.sort(key=lambda t: -t.get_popularity_score())
            
            logger.info("Generated %d recommendations for user context", len(templates[:limit]))
            return templates[:limit]
            
        except Exception as exc:
            logger.error("Failed to get recommended templates: %s", exc)
            return []
    
    def _generate_template_id(self, name: str, category: str) -> str:
        """Generate unique template ID."""
        import re
        
        # Clean name and category
        clean_name = re.sub(r'[^a-zA-Z0-9_-]', '_', name.lower())
        clean_category = re.sub(r'[^a-zA-Z0-9_-]', '_', category.lower())
        
        # Create base ID
        base_id = f"{clean_category}_{clean_name}"
        
        # Ensure uniqueness
        counter = 1
        template_id = base_id
        
        while self._template_id_exists(template_id):
            template_id = f"{base_id}_{counter}"
            counter += 1
        
        return template_id
    
    def _generate_custom_template_id(self, base_id: str) -> str:
        """Generate unique ID for custom template."""
        import uuid
        
        # Use base ID with UUID suffix for uniqueness
        suffix = str(uuid.uuid4())[:8]
        return f"{base_id}_custom_{suffix}"
    
    def _template_id_exists(self, template_id: str) -> bool:
        """Check if template ID already exists."""
        try:
            self.get_template(template_id)
            return True
        except TemplateNotFoundError:
            return False
        except Exception:
            return False
    
    def _save_template_to_storage(self, template: ODCSTemplate) -> None:
        """Save ODCSTemplate to storage backend."""
        # Convert to legacy Template format for storage compatibility
        from ..models.system_models import Template
        
        legacy_template = Template(
            id=template.id,
            name=template.name,
            description=template.description,
            category=template.category.name,
            industry=template.category.industry,
            use_case=template.category.use_case,
            template_data=template.content,
            created_by=template.created_by,
            created_at=template.created_at.isoformat()
        )
        
        self.storage.save_template(legacy_template)
    
    def _convert_legacy_template(self, legacy_template) -> ODCSTemplate:
        """Convert legacy Template to ODCSTemplate."""
        from ..models.system_models import Template
        
        if not isinstance(legacy_template, Template):
            raise ValueError("Expected Template instance")
        
        # Create TemplateCategory from legacy fields
        category = TemplateCategory(
            name=legacy_template.category,
            industry=legacy_template.industry,
            use_case=legacy_template.use_case,
            complexity_level=ComplexityLevel.BEGINNER  # Default for legacy templates
        )
        
        # Parse created_at timestamp
        created_at = datetime.now()
        if legacy_template.created_at:
            try:
                created_at = datetime.fromisoformat(legacy_template.created_at)
            except Exception:
                pass
        
        return ODCSTemplate(
            id=legacy_template.id,
            name=legacy_template.name,
            description=legacy_template.description,
            category=category,
            content=legacy_template.template_data,
            created_at=created_at,
            created_by=legacy_template.created_by
        )
    
    def _validate_structure_preservation(
        self,
        base_template: ODCSTemplate,
        custom_template: ODCSTemplate
    ) -> bool:
        """Validate that custom template preserves base template structure."""
        def has_same_keys(base_dict: dict, custom_dict: dict, path: str = "") -> bool:
            """Recursively check that all base keys exist in custom dict."""
            for key, value in base_dict.items():
                if key not in custom_dict:
                    logger.warning("Missing key in custom template: %s.%s", path, key)
                    return False
                
                if isinstance(value, dict) and isinstance(custom_dict[key], dict):
                    if not has_same_keys(value, custom_dict[key], f"{path}.{key}"):
                        return False
            
            return True
        
        return has_same_keys(base_template.content, custom_template.content)
    
    def _clear_category_cache(self, category_name: str) -> None:
        """Clear category cache entries."""
        keys_to_remove = [
            key for key in self._category_cache.keys()
            if key.startswith(f"{category_name}:")
        ]
        
        for key in keys_to_remove:
            del self._category_cache[key]
    
    def clear_all_caches(self) -> None:
        """Clear all internal caches."""
        self._category_cache.clear()
        self._popularity_cache.clear()
        logger.info("Cleared all template manager caches")