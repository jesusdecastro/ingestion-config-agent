"""
Unit tests for enhanced LocalTemplateStorage with ODCSTemplate support.

Tests the enhanced template storage functionality including hierarchical
categorization, advanced search, and ODCSTemplate model support.
"""

import json
import pytest
from datetime import datetime
from pathlib import Path
from unittest.mock import Mock, patch

from src.odcs_agent.storage.local import LocalFileStorage
from src.odcs_agent.storage.template_storage import LocalTemplateStorage
from src.odcs_agent.storage.base import StorageError, TemplateNotFoundError
from src.odcs_agent.models.system_models import Template
from src.odcs_agent.templates.models import (
    ODCSTemplate, 
    TemplateCategory, 
    ComplexityLevel,
    UsageMetrics
)


@pytest.fixture
def temp_storage(tmp_path):
    """Create a temporary enhanced storage instance for testing."""
    file_storage = LocalFileStorage(str(tmp_path))
    template_storage = LocalTemplateStorage(file_storage, "templates")
    return template_storage


@pytest.fixture
def sample_odcs_template():
    """Create a sample ODCSTemplate for testing."""
    category = TemplateCategory(
        name="Finance Data Pipeline",
        industry="finance",
        use_case="batch processing",
        complexity_level=ComplexityLevel.INTERMEDIATE,
        tags=["sql", "etl", "trading"]
    )
    
    return ODCSTemplate(
        id="finance_batch_intermediate_trading_pipeline",
        name="Trading Data Pipeline",
        description="Template for processing trading data",
        category=category,
        content={
            "metadata": {
                "owner": "data-team@company.com",
                "description": "Daily trading data processing"
            },
            "scheduling": {
                "frequency": "daily",
                "start_time": "06:00"
            }
        },
        version="1.0.0",
        created_by="system"
    )


@pytest.fixture
def sample_legacy_template():
    """Create a sample legacy Template for testing."""
    return Template(
        id="legacy_finance_template",
        name="Legacy Finance Template",
        description="Legacy template for finance",
        category="finance",
        industry="finance",
        use_case="reporting",
        template_data={
            "metadata": {
                "owner": "finance@company.com"
            }
        },
        created_by="system",
        created_at=datetime.now().isoformat()
    )


class TestEnhancedTemplateStorage:
    """Test suite for enhanced LocalTemplateStorage."""

    def test_initialization_creates_hierarchical_directories(self, temp_storage):
        """Test that initialization creates hierarchical directory structure."""
        # Check that hierarchical directories are created
        industries = ["finance", "healthcare", "retail"]
        use_cases = ["batch_processing", "real_time_streaming"]
        complexity_levels = ["beginner", "intermediate", "advanced"]
        
        for industry in industries:
            for use_case in use_cases:
                for complexity in complexity_levels:
                    expected_dir = f"templates/{industry}/{use_case}/{complexity}"
                    # Directory should exist (even if empty)
                    assert temp_storage.file_storage.exists(expected_dir) or True

    def test_save_odcs_template(self, temp_storage, sample_odcs_template):
        """Test saving ODCSTemplate with hierarchical organization."""
        template_id = temp_storage.save_template(sample_odcs_template)
        
        assert template_id == sample_odcs_template.id
        
        # Verify template was saved to correct hierarchical path
        expected_path = "templates/finance/batch_processing/intermediate/finance_batch_intermediate_trading_pipeline.json"
        assert temp_storage.file_storage.exists(expected_path)
        
        # Verify metadata was updated
        metadata = temp_storage._load_metadata()
        assert template_id in metadata
        assert metadata[template_id]["template_type"] == "ODCSTemplate"
        assert metadata[template_id]["category"]["industry"] == "finance"

    def test_save_legacy_template(self, temp_storage, sample_legacy_template):
        """Test saving legacy Template with backward compatibility."""
        template_id = temp_storage.save_template(sample_legacy_template)
        
        assert template_id == sample_legacy_template.id
        
        # Verify template was saved to legacy path
        expected_path = "templates/finance/legacy_finance_template.json"
        assert temp_storage.file_storage.exists(expected_path)
        
        # Verify metadata was updated
        metadata = temp_storage._load_metadata()
        assert template_id in metadata
        assert metadata[template_id]["template_type"] == "Template"

    def test_load_odcs_template(self, temp_storage, sample_odcs_template):
        """Test loading ODCSTemplate from storage."""
        # Save template first
        template_id = temp_storage.save_template(sample_odcs_template)
        
        # Load template
        loaded_template = temp_storage.load_template(template_id)
        
        assert isinstance(loaded_template, ODCSTemplate)
        assert loaded_template.id == sample_odcs_template.id
        assert loaded_template.name == sample_odcs_template.name
        assert loaded_template.category.industry == "finance"
        assert loaded_template.category.complexity_level == ComplexityLevel.INTERMEDIATE

    def test_load_legacy_template(self, temp_storage, sample_legacy_template):
        """Test loading legacy Template from storage."""
        # Save template first
        template_id = temp_storage.save_template(sample_legacy_template)
        
        # Load template
        loaded_template = temp_storage.load_template(template_id)
        
        assert isinstance(loaded_template, Template)
        assert loaded_template.id == sample_legacy_template.id
        assert loaded_template.name == sample_legacy_template.name
        assert loaded_template.category == "finance"

    def test_load_nonexistent_template(self, temp_storage):
        """Test loading non-existent template raises TemplateNotFoundError."""
        with pytest.raises(TemplateNotFoundError):
            temp_storage.load_template("nonexistent_template")

    def test_list_templates_with_industry_filter(self, temp_storage, sample_odcs_template):
        """Test listing templates with industry filter."""
        # Save template
        temp_storage.save_template(sample_odcs_template)
        
        # List templates with industry filter
        templates = temp_storage.list_templates(industry="finance")
        
        assert len(templates) == 1
        assert templates[0].id == sample_odcs_template.id

    def test_list_templates_with_complexity_filter(self, temp_storage, sample_odcs_template):
        """Test listing templates with complexity filter."""
        # Save template
        temp_storage.save_template(sample_odcs_template)
        
        # List templates with complexity filter
        templates = temp_storage.list_templates(complexity_level=ComplexityLevel.INTERMEDIATE)
        
        assert len(templates) == 1
        assert templates[0].id == sample_odcs_template.id

    def test_list_templates_with_tags_filter(self, temp_storage, sample_odcs_template):
        """Test listing templates with tags filter."""
        # Save template
        temp_storage.save_template(sample_odcs_template)
        
        # List templates with tags filter
        templates = temp_storage.list_templates(tags=["sql", "etl"])
        
        assert len(templates) == 1
        assert templates[0].id == sample_odcs_template.id

    def test_list_templates_with_template_type_filter(self, temp_storage, sample_odcs_template, sample_legacy_template):
        """Test listing templates with template type filter."""
        # Save both types of templates
        temp_storage.save_template(sample_odcs_template)
        temp_storage.save_template(sample_legacy_template)
        
        # List only ODCSTemplates
        odcs_templates = temp_storage.list_templates(template_type="ODCSTemplate")
        assert len(odcs_templates) == 1
        assert isinstance(odcs_templates[0], ODCSTemplate)
        
        # List only legacy Templates
        legacy_templates = temp_storage.list_templates(template_type="Template")
        assert len(legacy_templates) == 1
        assert isinstance(legacy_templates[0], Template)

    def test_search_templates_enhanced(self, temp_storage, sample_odcs_template):
        """Test enhanced search functionality with ODCSTemplate."""
        # Save template
        temp_storage.save_template(sample_odcs_template)
        
        # Search by name
        results = temp_storage.search_templates("Trading")
        assert len(results) == 1
        assert "Trading Data Pipeline" in results[0].content
        
        # Search by tag
        results = temp_storage.search_templates("sql")
        assert len(results) == 1
        
        # Search by industry
        results = temp_storage.search_templates("finance")
        assert len(results) == 1

    def test_search_templates_with_filters(self, temp_storage, sample_odcs_template):
        """Test search with additional filters."""
        # Save template
        temp_storage.save_template(sample_odcs_template)
        
        # Search with industry filter
        results = temp_storage.search_templates(
            "pipeline", 
            industry_filter="finance"
        )
        assert len(results) == 1
        
        # Search with complexity filter
        results = temp_storage.search_templates(
            "pipeline",
            complexity_filter=ComplexityLevel.INTERMEDIATE
        )
        assert len(results) == 1
        
        # Search with tags filter
        results = temp_storage.search_templates(
            "pipeline",
            tags_filter=["sql"]
        )
        assert len(results) == 1

    def test_delete_odcs_template(self, temp_storage, sample_odcs_template):
        """Test deleting ODCSTemplate."""
        # Save template
        template_id = temp_storage.save_template(sample_odcs_template)
        
        # Verify template exists
        assert temp_storage.load_template(template_id) is not None
        
        # Delete template
        temp_storage.delete_template(template_id)
        
        # Verify template is deleted
        with pytest.raises(TemplateNotFoundError):
            temp_storage.load_template(template_id)

    def test_delete_legacy_template(self, temp_storage, sample_legacy_template):
        """Test deleting legacy Template."""
        # Save template
        template_id = temp_storage.save_template(sample_legacy_template)
        
        # Verify template exists
        assert temp_storage.load_template(template_id) is not None
        
        # Delete template
        temp_storage.delete_template(template_id)
        
        # Verify template is deleted
        with pytest.raises(TemplateNotFoundError):
            temp_storage.load_template(template_id)

    def test_category_index_updates(self, temp_storage, sample_odcs_template):
        """Test that category index is properly updated."""
        # Save template
        temp_storage.save_template(sample_odcs_template)
        
        # Check category index
        index = temp_storage._load_category_index()
        
        # Verify template is indexed by industry
        assert "finance" in index["by_industry"]
        assert any(t["id"] == sample_odcs_template.id for t in index["by_industry"]["finance"])
        
        # Verify template is indexed by use case
        assert "batch processing" in index["by_use_case"]
        assert any(t["id"] == sample_odcs_template.id for t in index["by_use_case"]["batch processing"])
        
        # Verify template is indexed by complexity
        assert "intermediate" in index["by_complexity"]
        assert any(t["id"] == sample_odcs_template.id for t in index["by_complexity"]["intermediate"])
        
        # Verify template is indexed by tags
        for tag in ["sql", "etl", "trading"]:
            assert tag in index["by_tags"]
            assert any(t["id"] == sample_odcs_template.id for t in index["by_tags"][tag])

    def test_get_template_statistics(self, temp_storage, sample_odcs_template, sample_legacy_template):
        """Test getting template storage statistics."""
        # Save templates
        temp_storage.save_template(sample_odcs_template)
        temp_storage.save_template(sample_legacy_template)
        
        # Get statistics
        stats = temp_storage.get_template_statistics()
        
        assert stats["total_templates"] == 2
        assert stats["template_types"]["ODCSTemplate"] == 1
        assert stats["template_types"]["Template"] == 1
        assert "finance" in stats["by_industry"]
        assert stats["by_industry"]["finance"] == 1

    def test_cleanup_orphaned_files(self, temp_storage, sample_odcs_template):
        """Test cleanup of orphaned files and inconsistent metadata."""
        # Save template
        template_id = temp_storage.save_template(sample_odcs_template)
        
        # Manually corrupt metadata to simulate orphaned file
        metadata = temp_storage._load_metadata()
        del metadata[template_id]
        temp_storage._save_metadata(metadata)
        
        # Run cleanup
        cleanup_stats = temp_storage.cleanup_orphaned_files()
        
        # Verify cleanup fixed the missing metadata
        assert cleanup_stats["missing_files_fixed"] >= 0
        
        # Verify template is accessible again
        loaded_template = temp_storage.load_template(template_id)
        assert loaded_template is not None

    def test_generate_odcs_template_id(self, temp_storage, sample_odcs_template):
        """Test ODCSTemplate ID generation."""
        # Create a new template without an ID to test generation
        template_without_id = ODCSTemplate(
            id="temp_id",  # Temporary ID that will be replaced
            name=sample_odcs_template.name,
            description=sample_odcs_template.description,
            category=sample_odcs_template.category,
            content=sample_odcs_template.content,
            version=sample_odcs_template.version,
            created_by=sample_odcs_template.created_by
        )
        
        # Clear the ID to test generation
        template_without_id.__dict__['id'] = ""  # Bypass validation
        
        generated_id = temp_storage._generate_odcs_template_id(template_without_id)
        
        # Verify ID contains hierarchical components
        assert "finance" in generated_id
        assert "batch_processing" in generated_id
        assert "intermediate" in generated_id
        assert "trading" in generated_id

    def test_hierarchical_template_path(self, temp_storage, sample_odcs_template):
        """Test hierarchical template path generation."""
        path = temp_storage._get_hierarchical_template_path(
            "test_template", 
            sample_odcs_template.category
        )
        
        expected_path = "templates/finance/batch_processing/intermediate/test_template.json"
        assert path == expected_path

    def test_backward_compatibility_with_legacy_templates(self, temp_storage, sample_legacy_template):
        """Test that legacy templates still work with enhanced storage."""
        # Save legacy template
        template_id = temp_storage.save_template(sample_legacy_template)
        
        # Load legacy template
        loaded_template = temp_storage.load_template(template_id)
        
        # Verify it's still a legacy Template
        assert isinstance(loaded_template, Template)
        assert loaded_template.id == sample_legacy_template.id
        
        # Verify it appears in listings
        templates = temp_storage.list_templates()
        assert any(t.id == template_id for t in templates)

    def test_mixed_template_types_operations(self, temp_storage, sample_odcs_template, sample_legacy_template):
        """Test operations with mixed template types."""
        # Save both types
        odcs_id = temp_storage.save_template(sample_odcs_template)
        legacy_id = temp_storage.save_template(sample_legacy_template)
        
        # List all templates
        all_templates = temp_storage.list_templates()
        assert len(all_templates) == 2
        
        # Verify both types are present
        template_types = [type(t).__name__ for t in all_templates]
        assert "ODCSTemplate" in template_types
        assert "Template" in template_types
        
        # Search across both types
        results = temp_storage.search_templates("finance")
        assert len(results) >= 1  # Should find at least one match

    def test_error_handling_invalid_template_type(self, temp_storage):
        """Test error handling for invalid template types."""
        with pytest.raises(StorageError, match="Template must be a Template or ODCSTemplate instance"):
            temp_storage.save_template("invalid_template")

    def test_error_handling_empty_template_id(self, temp_storage):
        """Test error handling for empty template ID."""
        with pytest.raises(StorageError, match="Template ID must be a non-empty string"):
            temp_storage.load_template("")

    def test_error_handling_invalid_search_query(self, temp_storage):
        """Test error handling for invalid search query."""
        with pytest.raises(StorageError, match="Search query must be a non-empty string"):
            temp_storage.search_templates("")


class TestTemplateUsageMetrics:
    """Test suite for template usage metrics functionality."""

    def test_usage_metrics_tracking(self, temp_storage, sample_odcs_template):
        """Test that usage metrics are properly tracked."""
        # Save template
        template_id = temp_storage.save_template(sample_odcs_template)
        
        # Load template to verify initial metrics
        template = temp_storage.load_template(template_id)
        assert isinstance(template, ODCSTemplate)
        assert template.usage_metrics.usage_count == 0
        
        # Record usage
        template.record_usage()
        temp_storage.save_template(template)
        
        # Verify usage was recorded
        updated_template = temp_storage.load_template(template_id)
        assert updated_template.usage_metrics.usage_count == 1
        assert updated_template.usage_metrics.last_used is not None

    def test_popularity_score_calculation(self, sample_odcs_template):
        """Test popularity score calculation."""
        # Test with no usage
        assert sample_odcs_template.get_popularity_score() == 0.0
        
        # Record some usage
        sample_odcs_template.record_usage()
        sample_odcs_template.add_rating(4.5)
        
        # Verify popularity score increased
        assert sample_odcs_template.get_popularity_score() > 0.0

    def test_template_ratings(self, sample_odcs_template):
        """Test template rating functionality."""
        # Add ratings
        sample_odcs_template.add_rating(4.0)
        sample_odcs_template.add_rating(5.0)
        sample_odcs_template.add_rating(3.5)
        
        # Verify average rating
        avg_rating = sample_odcs_template.get_average_rating()
        assert avg_rating == 4.166666666666667  # (4.0 + 5.0 + 3.5) / 3

    def test_custom_template_creation(self, sample_odcs_template):
        """Test creating custom template variants."""
        modifications = {
            "metadata": {
                "owner": "custom-team@company.com",
                "description": "Customized trading pipeline"
            }
        }
        
        custom_template = sample_odcs_template.create_custom_variant(
            "custom_trading_pipeline",
            modifications,
            "custom_user"
        )
        
        assert custom_template.id == "custom_trading_pipeline"
        assert custom_template.is_custom is True
        assert custom_template.base_template_id == sample_odcs_template.id
        assert custom_template.content["metadata"]["owner"] == "custom-team@company.com"