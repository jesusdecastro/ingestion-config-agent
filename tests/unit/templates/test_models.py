"""
Unit tests for template models.

Tests the template categorization, usage metrics, and ODCSTemplate models
with validation and business logic.
"""

import pytest
from datetime import datetime, timedelta
from pydantic import ValidationError

from src.odcs_agent.templates.models import (
    ComplexityLevel,
    TemplateCategory,
    UsageMetrics,
    ODCSTemplate,
    TemplateValidationResult
)


class TestTemplateCategory:
    """Test TemplateCategory model."""
    
    def test_valid_category_creation(self):
        """Test creating valid template category."""
        category = TemplateCategory(
            name="Finance Templates",
            industry="finance",
            use_case="trading_data",
            complexity_level=ComplexityLevel.INTERMEDIATE,
            tags=["trading", "real-time", "scd2"]
        )
        
        assert category.name == "Finance Templates"
        assert category.industry == "finance"
        assert category.use_case == "trading_data"
        assert category.complexity_level == ComplexityLevel.INTERMEDIATE
        assert category.tags == ["trading", "real-time", "scd2"]
    
    def test_category_with_minimal_fields(self):
        """Test category with only required fields."""
        category = TemplateCategory(
            name="Basic Template",
            use_case="data_ingestion",
            complexity_level=ComplexityLevel.BEGINNER
        )
        
        assert category.name == "Basic Template"
        assert category.industry is None
        assert category.use_case == "data_ingestion"
        assert category.complexity_level == ComplexityLevel.BEGINNER
        assert category.tags == []
    
    def test_empty_name_validation(self):
        """Test validation of empty name."""
        with pytest.raises(ValidationError) as exc_info:
            TemplateCategory(
                name="",
                use_case="test",
                complexity_level=ComplexityLevel.BEGINNER
            )
        
        assert "Field cannot be empty" in str(exc_info.value)
    
    def test_empty_use_case_validation(self):
        """Test validation of empty use case."""
        with pytest.raises(ValidationError) as exc_info:
            TemplateCategory(
                name="Test",
                use_case="",
                complexity_level=ComplexityLevel.BEGINNER
            )
        
        assert "Field cannot be empty" in str(exc_info.value)
    
    def test_tags_cleaning(self):
        """Test that tags are cleaned and normalized."""
        category = TemplateCategory(
            name="Test",
            use_case="test",
            complexity_level=ComplexityLevel.BEGINNER,
            tags=["  Trading  ", "REAL-TIME", "", "  scd2  "]
        )
        
        assert category.tags == ["trading", "real-time", "scd2"]


class TestUsageMetrics:
    """Test UsageMetrics model."""
    
    def test_default_metrics(self):
        """Test default usage metrics."""
        metrics = UsageMetrics()
        
        assert metrics.usage_count == 0
        assert metrics.last_used is None
        assert metrics.popularity_score == 0.0
        assert metrics.user_ratings == []
    
    def test_record_usage(self):
        """Test recording template usage."""
        metrics = UsageMetrics()
        initial_time = datetime.now()
        
        metrics.record_usage()
        
        assert metrics.usage_count == 1
        assert metrics.last_used is not None
        assert metrics.last_used >= initial_time
        assert metrics.popularity_score > 0.0
    
    def test_multiple_usage_records(self):
        """Test multiple usage recordings."""
        metrics = UsageMetrics()
        
        for i in range(5):
            metrics.record_usage()
        
        assert metrics.usage_count == 5
        assert metrics.popularity_score > 0.0
    
    def test_add_rating(self):
        """Test adding user ratings."""
        metrics = UsageMetrics()
        
        metrics.add_rating(4.5)
        metrics.add_rating(3.8)
        
        assert len(metrics.user_ratings) == 2
        assert 4.5 in metrics.user_ratings
        assert 3.8 in metrics.user_ratings
        assert metrics.popularity_score > 0.0
    
    def test_invalid_rating_validation(self):
        """Test validation of invalid ratings."""
        metrics = UsageMetrics()
        
        with pytest.raises(ValueError) as exc_info:
            metrics.add_rating(0.5)  # Too low
        assert "Rating must be between 1.0 and 5.0" in str(exc_info.value)
        
        with pytest.raises(ValueError) as exc_info:
            metrics.add_rating(5.5)  # Too high
        assert "Rating must be between 1.0 and 5.0" in str(exc_info.value)
    
    def test_popularity_score_calculation(self):
        """Test popularity score calculation."""
        metrics = UsageMetrics()
        
        # Test with usage only
        metrics.record_usage()
        usage_only_score = metrics.popularity_score
        assert usage_only_score > 0.0
        
        # Test with ratings
        metrics.add_rating(5.0)
        with_rating_score = metrics.popularity_score
        assert with_rating_score > usage_only_score
        
        # Test with recency (simulate old usage)
        old_metrics = UsageMetrics(
            usage_count=1,
            last_used=datetime.now() - timedelta(days=60)
        )
        old_score = old_metrics.calculate_popularity_score()
        assert old_score < metrics.popularity_score
    
    def test_negative_usage_count_validation(self):
        """Test validation of negative usage count."""
        with pytest.raises(ValidationError) as exc_info:
            UsageMetrics(usage_count=-1)
        
        assert "Usage count cannot be negative" in str(exc_info.value)
    
    def test_invalid_popularity_score_validation(self):
        """Test validation of invalid popularity score."""
        with pytest.raises(ValidationError) as exc_info:
            UsageMetrics(popularity_score=-1.0)
        
        assert "Popularity score must be between 0.0 and 100.0" in str(exc_info.value)
        
        with pytest.raises(ValidationError) as exc_info:
            UsageMetrics(popularity_score=101.0)
        
        assert "Popularity score must be between 0.0 and 100.0" in str(exc_info.value)


class TestODCSTemplate:
    """Test ODCSTemplate model."""
    
    @pytest.fixture
    def sample_category(self):
        """Sample template category for testing."""
        return TemplateCategory(
            name="Finance",
            industry="finance",
            use_case="trading_data",
            complexity_level=ComplexityLevel.INTERMEDIATE
        )
    
    @pytest.fixture
    def sample_content(self):
        """Sample ODCS content for testing."""
        return {
            "metadata": {
                "api_version": "1.0.0",
                "kind": "DataContract",
                "id": "test-contract",
                "version": "1.0.0",
                "status": "active",
                "owner": "data-team",
                "contact": "data@company.com"
            },
            "scheduling": {
                "scheduler": "airflow",
                "schedule": {"cron": "0 2 * * *"}
            },
            "technical_ingestion": {
                "environment": {"type": "production"},
                "source": {"type": "database"},
                "target": {"type": "s3"}
            },
            "functional_ingestion": {
                "environment": {"type": "production"},
                "ingestion": {"type": "snapshot", "mode": "full"},
                "source": {"format": "parquet"},
                "target": {"table": "trading_data"}
            }
        }
    
    def test_valid_template_creation(self, sample_category, sample_content):
        """Test creating valid ODCS template."""
        template = ODCSTemplate(
            id="finance_trading_template",
            name="Finance Trading Template",
            description="Template for trading data ingestion",
            category=sample_category,
            content=sample_content
        )
        
        assert template.id == "finance_trading_template"
        assert template.name == "Finance Trading Template"
        assert template.description == "Template for trading data ingestion"
        assert template.category == sample_category
        assert template.content == sample_content
        assert template.version == "1.0.0"
        assert template.created_by == "system"
        assert not template.is_custom
        assert template.base_template_id is None
    
    def test_template_with_custom_fields(self, sample_category, sample_content):
        """Test template with custom fields."""
        template = ODCSTemplate(
            id="custom_template",
            name="Custom Template",
            description="Custom template",
            category=sample_category,
            content=sample_content,
            version="2.1.0",
            created_by="user123",
            is_custom=True,
            base_template_id="base_template_id"
        )
        
        assert template.version == "2.1.0"
        assert template.created_by == "user123"
        assert template.is_custom
        assert template.base_template_id == "base_template_id"
    
    def test_empty_id_validation(self, sample_category, sample_content):
        """Test validation of empty ID."""
        with pytest.raises(ValidationError) as exc_info:
            ODCSTemplate(
                id="",
                name="Test",
                description="Test",
                category=sample_category,
                content=sample_content
            )
        
        assert "Field cannot be empty" in str(exc_info.value)
    
    def test_empty_name_validation(self, sample_category, sample_content):
        """Test validation of empty name."""
        with pytest.raises(ValidationError) as exc_info:
            ODCSTemplate(
                id="test",
                name="",
                description="Test",
                category=sample_category,
                content=sample_content
            )
        
        assert "Field cannot be empty" in str(exc_info.value)
    
    def test_invalid_version_format(self, sample_category, sample_content):
        """Test validation of invalid version format."""
        with pytest.raises(ValidationError) as exc_info:
            ODCSTemplate(
                id="test",
                name="Test",
                description="Test",
                category=sample_category,
                content=sample_content,
                version="1.0"  # Invalid format
            )
        
        assert "Version must follow semantic versioning" in str(exc_info.value)
    
    def test_empty_content_validation(self, sample_category):
        """Test validation of empty content."""
        with pytest.raises(ValidationError) as exc_info:
            ODCSTemplate(
                id="test",
                name="Test",
                description="Test",
                category=sample_category,
                content={}
            )
        
        assert "Template content cannot be empty" in str(exc_info.value)
    
    def test_record_usage(self, sample_category, sample_content):
        """Test recording template usage."""
        template = ODCSTemplate(
            id="test",
            name="Test",
            description="Test",
            category=sample_category,
            content=sample_content
        )
        
        initial_usage = template.usage_metrics.usage_count
        initial_updated = template.updated_at
        
        template.record_usage()
        
        assert template.usage_metrics.usage_count == initial_usage + 1
        assert template.updated_at != initial_updated
        assert template.usage_metrics.last_used is not None
    
    def test_add_rating(self, sample_category, sample_content):
        """Test adding template rating."""
        template = ODCSTemplate(
            id="test",
            name="Test",
            description="Test",
            category=sample_category,
            content=sample_content
        )
        
        template.add_rating(4.5)
        
        assert 4.5 in template.usage_metrics.user_ratings
        assert template.updated_at is not None
    
    def test_get_popularity_score(self, sample_category, sample_content):
        """Test getting popularity score."""
        template = ODCSTemplate(
            id="test",
            name="Test",
            description="Test",
            category=sample_category,
            content=sample_content
        )
        
        initial_score = template.get_popularity_score()
        assert initial_score == 0.0
        
        template.record_usage()
        template.add_rating(5.0)
        
        updated_score = template.get_popularity_score()
        assert updated_score > initial_score
    
    def test_is_popular(self, sample_category, sample_content):
        """Test popularity check."""
        template = ODCSTemplate(
            id="test",
            name="Test",
            description="Test",
            category=sample_category,
            content=sample_content
        )
        
        assert not template.is_popular()
        
        # Simulate high usage and ratings
        for _ in range(10):
            template.record_usage()
            template.add_rating(5.0)
        
        assert template.is_popular()
    
    def test_get_average_rating(self, sample_category, sample_content):
        """Test getting average rating."""
        template = ODCSTemplate(
            id="test",
            name="Test",
            description="Test",
            category=sample_category,
            content=sample_content
        )
        
        assert template.get_average_rating() is None
        
        template.add_rating(4.0)
        template.add_rating(5.0)
        
        avg_rating = template.get_average_rating()
        assert avg_rating == 4.5
    
    def test_create_custom_variant(self, sample_category, sample_content):
        """Test creating custom template variant."""
        base_template = ODCSTemplate(
            id="base_template",
            name="Base Template",
            description="Base template",
            category=sample_category,
            content=sample_content
        )
        
        modifications = {
            "metadata": {
                "id": "custom-contract",
                "owner": "custom-team"
            }
        }
        
        custom_template = base_template.create_custom_variant(
            new_id="custom_template",
            modifications=modifications,
            created_by="user123"
        )
        
        assert custom_template.id == "custom_template"
        assert custom_template.name == "Base Template (Custom)"
        assert custom_template.is_custom
        assert custom_template.base_template_id == "base_template"
        assert custom_template.created_by == "user123"
        assert custom_template.content["metadata"]["id"] == "custom-contract"
        assert custom_template.content["metadata"]["owner"] == "custom-team"
        # Verify other fields are preserved
        assert custom_template.content["metadata"]["api_version"] == "1.0.0"


class TestTemplateValidationResult:
    """Test TemplateValidationResult model."""
    
    def test_default_validation_result(self):
        """Test default validation result."""
        result = TemplateValidationResult(is_valid=True)
        
        assert result.is_valid
        assert result.template_id is None
        assert result.schema_compliance
        assert result.structure_preserved
        assert result.customization_valid
        assert len(result.errors) == 0
    
    def test_add_template_error(self):
        """Test adding template-specific error."""
        result = TemplateValidationResult(is_valid=True)
        
        result.add_template_error(
            "content.metadata",
            "Invalid metadata structure",
            affects_compliance=True,
            affects_structure=True
        )
        
        assert not result.is_valid
        assert not result.schema_compliance
        assert not result.structure_preserved
        assert not result.customization_valid
        assert len(result.errors) == 1
        assert result.errors[0].field_path == "content.metadata"
        assert result.errors[0].message == "Invalid metadata structure"