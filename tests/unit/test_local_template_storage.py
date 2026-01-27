"""
Unit tests for LocalTemplateStorage.

Tests template storage operations including save, load, list, search, and delete
with category and industry filtering.
"""

import pytest
import json
from datetime import datetime

from src.odcs_agent.storage.local import LocalFileStorage
from src.odcs_agent.storage.template_storage import LocalTemplateStorage
from src.odcs_agent.storage.base import StorageError, TemplateNotFoundError
from src.odcs_agent.models.system_models import Template


@pytest.fixture
def temp_storage(tmp_path):
    """Create a temporary storage instance for testing."""
    file_storage = LocalFileStorage(str(tmp_path))
    template_storage = LocalTemplateStorage(file_storage, "templates")
    return template_storage


@pytest.fixture
def sample_template():
    """Create a sample template for testing."""
    return Template(
        id="finance_batch_processing",
        name="Finance Batch Processing",
        description="Template for batch processing financial data",
        category="finance",
        industry="banking",
        use_case="batch-processing",
        template_data={
            "metadata": {
                "api_version": "v1",
                "kind": "DataContract",
                "status": "active"
            },
            "scheduling": {
                "scheduler": "airflow",
                "schedule": {"cron": "0 2 * * *"}
            }
        },
        created_by="test_user",
        created_at=datetime.now().isoformat()
    )


class TestLocalTemplateStorage:
    """Test suite for LocalTemplateStorage."""

    def test_initialization(self, temp_storage):
        """Test that storage initializes correctly."""
        assert temp_storage is not None
        assert temp_storage.templates_dir == "templates"

    def test_save_template_success(self, temp_storage, sample_template):
        """Test saving a template successfully."""
        template_id = temp_storage.save_template(sample_template)
        
        assert template_id == sample_template.id
        assert temp_storage._template_exists(template_id)

    def test_save_template_without_id(self, temp_storage):
        """Test saving a template without an ID generates one."""
        template = Template(
            id="",
            name="Test Template",
            description="Test description",
            category="finance",
            industry="banking",
            use_case="test-case",
            template_data={"test": "data"},
            created_by="test_user",
            created_at=datetime.now().isoformat()
        )
        
        template_id = temp_storage.save_template(template)
        
        assert template_id
        assert template_id.startswith("finance_")

    def test_save_template_missing_required_fields(self, temp_storage):
        """Test that saving template with missing required fields raises error."""
        template = Template(
            id="test_id",
            name="",  # Missing name
            description="Test",
            category="finance",
            industry="banking",
            use_case="test",
            template_data={},
            created_by="test",
            created_at=datetime.now().isoformat()
        )
        
        with pytest.raises(StorageError, match="Template name is required"):
            temp_storage.save_template(template)

    def test_load_template_success(self, temp_storage, sample_template):
        """Test loading a template successfully."""
        # Save template first
        template_id = temp_storage.save_template(sample_template)
        
        # Load it back
        loaded_template = temp_storage.load_template(template_id)
        
        assert loaded_template.id == sample_template.id
        assert loaded_template.name == sample_template.name
        assert loaded_template.category == sample_template.category
        assert loaded_template.industry == sample_template.industry

    def test_load_template_not_found(self, temp_storage):
        """Test loading a non-existent template raises error."""
        with pytest.raises(TemplateNotFoundError, match="Template not found"):
            temp_storage.load_template("nonexistent_template")

    def test_load_template_invalid_id(self, temp_storage):
        """Test loading template with invalid ID raises error."""
        with pytest.raises(StorageError, match="Template ID must be a non-empty string"):
            temp_storage.load_template("")

    def test_list_templates_all(self, temp_storage, sample_template):
        """Test listing all templates."""
        # Save multiple templates
        template1 = sample_template
        temp_storage.save_template(template1)
        
        template2 = Template(
            id="healthcare_streaming",
            name="Healthcare Streaming",
            description="Template for streaming healthcare data",
            category="healthcare",
            industry="medical",
            use_case="real-time-streaming",
            template_data={"test": "data"},
            created_by="test_user",
            created_at=datetime.now().isoformat()
        )
        temp_storage.save_template(template2)
        
        # List all templates
        templates = temp_storage.list_templates()
        
        assert len(templates) == 2
        assert any(t.id == template1.id for t in templates)
        assert any(t.id == template2.id for t in templates)

    def test_list_templates_by_category(self, temp_storage, sample_template):
        """Test listing templates filtered by category."""
        # Save templates in different categories
        template1 = sample_template  # finance
        temp_storage.save_template(template1)
        
        template2 = Template(
            id="healthcare_streaming",
            name="Healthcare Streaming",
            description="Template for streaming healthcare data",
            category="healthcare",
            industry="medical",
            use_case="real-time-streaming",
            template_data={"test": "data"},
            created_by="test_user",
            created_at=datetime.now().isoformat()
        )
        temp_storage.save_template(template2)
        
        # List only finance templates
        finance_templates = temp_storage.list_templates(category="finance")
        
        assert len(finance_templates) == 1
        assert finance_templates[0].category == "finance"

    def test_list_templates_by_industry(self, temp_storage, sample_template):
        """Test listing templates filtered by industry."""
        # Save templates with different industries
        template1 = sample_template  # banking
        temp_storage.save_template(template1)
        
        template2 = Template(
            id="finance_insurance",
            name="Finance Insurance",
            description="Template for insurance data",
            category="finance",
            industry="insurance",
            use_case="batch-processing",
            template_data={"test": "data"},
            created_by="test_user",
            created_at=datetime.now().isoformat()
        )
        temp_storage.save_template(template2)
        
        # List only banking templates
        banking_templates = temp_storage.list_templates(industry="banking")
        
        assert len(banking_templates) == 1
        assert banking_templates[0].industry == "banking"

    def test_list_templates_empty(self, temp_storage):
        """Test listing templates when none exist."""
        templates = temp_storage.list_templates()
        assert len(templates) == 0

    def test_search_templates_by_name(self, temp_storage, sample_template):
        """Test searching templates by name."""
        temp_storage.save_template(sample_template)
        
        results = temp_storage.search_templates("Finance")
        
        assert len(results) > 0
        assert "Finance Batch Processing" in results[0].content

    def test_search_templates_by_description(self, temp_storage, sample_template):
        """Test searching templates by description."""
        temp_storage.save_template(sample_template)
        
        results = temp_storage.search_templates("batch processing")
        
        assert len(results) > 0
        assert results[0].relevance_score > 0

    def test_search_templates_by_category(self, temp_storage, sample_template):
        """Test searching templates by category."""
        temp_storage.save_template(sample_template)
        
        results = temp_storage.search_templates("finance")
        
        assert len(results) > 0
        assert "finance" in results[0].content.lower()

    def test_search_templates_by_use_case(self, temp_storage, sample_template):
        """Test searching templates by use case."""
        temp_storage.save_template(sample_template)
        
        results = temp_storage.search_templates("batch-processing")
        
        assert len(results) > 0

    def test_search_templates_no_results(self, temp_storage, sample_template):
        """Test searching with query that matches nothing."""
        temp_storage.save_template(sample_template)
        
        results = temp_storage.search_templates("nonexistent_query_xyz")
        
        assert len(results) == 0

    def test_search_templates_relevance_ordering(self, temp_storage):
        """Test that search results are ordered by relevance."""
        # Create templates with varying relevance
        template1 = Template(
            id="exact_match",
            name="Finance",  # Exact match
            description="Test",
            category="finance",
            industry="banking",
            use_case="test",
            template_data={"test": "data"},
            created_by="test",
            created_at=datetime.now().isoformat()
        )
        
        template2 = Template(
            id="partial_match",
            name="Test Template",
            description="This is about finance",  # Partial match
            category="healthcare",
            industry="medical",
            use_case="test",
            template_data={"test": "data"},
            created_by="test",
            created_at=datetime.now().isoformat()
        )
        
        temp_storage.save_template(template1)
        temp_storage.save_template(template2)
        
        results = temp_storage.search_templates("finance")
        
        assert len(results) == 2
        # Exact match should have higher relevance
        assert results[0].relevance_score > results[1].relevance_score

    def test_search_templates_empty_query(self, temp_storage):
        """Test searching with empty query raises error."""
        with pytest.raises(StorageError, match="Search query must be a non-empty string"):
            temp_storage.search_templates("")

    def test_delete_template_success(self, temp_storage, sample_template):
        """Test deleting a template successfully."""
        # Save template first
        template_id = temp_storage.save_template(sample_template)
        
        # Verify it exists
        assert temp_storage._template_exists(template_id)
        
        # Delete it
        temp_storage.delete_template(template_id)
        
        # Verify it's gone
        assert not temp_storage._template_exists(template_id)

    def test_delete_template_not_found(self, temp_storage):
        """Test deleting a non-existent template raises error."""
        with pytest.raises(TemplateNotFoundError, match="Template not found"):
            temp_storage.delete_template("nonexistent_template")

    def test_delete_template_invalid_id(self, temp_storage):
        """Test deleting template with invalid ID raises error."""
        with pytest.raises(StorageError, match="Template ID must be a non-empty string"):
            temp_storage.delete_template("")

    def test_template_metadata_tracking(self, temp_storage, sample_template):
        """Test that template metadata is properly tracked."""
        template_id = temp_storage.save_template(sample_template)
        
        metadata = temp_storage._load_metadata()
        
        assert template_id in metadata
        assert metadata[template_id]["name"] == sample_template.name
        assert metadata[template_id]["category"] == sample_template.category
        assert metadata[template_id]["industry"] == sample_template.industry

    def test_template_id_generation_uniqueness(self, temp_storage):
        """Test that generated template IDs are unique."""
        template1 = Template(
            id="",
            name="Test Template",
            description="Test",
            category="finance",
            industry="banking",
            use_case="test",
            template_data={"test": "data"},
            created_by="test",
            created_at=datetime.now().isoformat()
        )
        
        template2 = Template(
            id="",
            name="Test Template",  # Same name
            description="Test",
            category="finance",  # Same category
            industry="banking",
            use_case="test",
            template_data={"test": "data"},
            created_by="test",
            created_at=datetime.now().isoformat()
        )
        
        id1 = temp_storage.save_template(template1)
        id2 = temp_storage.save_template(template2)
        
        assert id1 != id2

    def test_save_and_load_complex_template_data(self, temp_storage):
        """Test saving and loading template with complex nested data."""
        complex_template = Template(
            id="complex_template",
            name="Complex Template",
            description="Template with complex nested data",
            category="finance",
            industry="banking",
            use_case="complex-processing",
            template_data={
                "metadata": {
                    "api_version": "v1",
                    "kind": "DataContract",
                    "nested": {
                        "deep": {
                            "value": "test"
                        }
                    }
                },
                "arrays": [1, 2, 3, {"key": "value"}],
                "boolean": True,
                "null_value": None
            },
            created_by="test_user",
            created_at=datetime.now().isoformat()
        )
        
        template_id = temp_storage.save_template(complex_template)
        loaded_template = temp_storage.load_template(template_id)
        
        assert loaded_template.template_data == complex_template.template_data

    def test_list_templates_sorted(self, temp_storage):
        """Test that listed templates are sorted by category and name."""
        templates = [
            Template(
                id="z_template",
                name="Z Template",
                description="Test",
                category="finance",
                industry="banking",
                use_case="test",
                template_data={"test": "data"},
                created_by="test",
                created_at=datetime.now().isoformat()
            ),
            Template(
                id="a_template",
                name="A Template",
                description="Test",
                category="finance",
                industry="banking",
                use_case="test",
                template_data={"test": "data"},
                created_by="test",
                created_at=datetime.now().isoformat()
            ),
            Template(
                id="healthcare_template",
                name="Healthcare Template",
                description="Test",
                category="healthcare",
                industry="medical",
                use_case="test",
                template_data={"test": "data"},
                created_by="test",
                created_at=datetime.now().isoformat()
            )
        ]
        
        for template in templates:
            temp_storage.save_template(template)
        
        listed_templates = temp_storage.list_templates()
        
        # Should be sorted by category first, then name
        assert listed_templates[0].category == "finance"
        assert listed_templates[0].name == "A Template"
        assert listed_templates[1].category == "finance"
        assert listed_templates[1].name == "Z Template"
        assert listed_templates[2].category == "healthcare"
