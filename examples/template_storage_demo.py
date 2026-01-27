#!/usr/bin/env python3
"""
Template Storage Demo

Demonstrates the LocalTemplateStorage functionality including:
- Creating and saving templates
- Loading templates by ID
- Listing templates with filtering
- Searching templates
- Template categorization and metadata management
"""

import tempfile
from datetime import datetime
from pathlib import Path

import sys
from pathlib import Path

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from odcs_agent.storage.local import LocalFileStorage
from odcs_agent.storage.template_storage import LocalTemplateStorage
from odcs_agent.models.system_models import Template


def create_sample_templates():
    """Create sample templates for different industries and use cases."""
    templates = [
        Template(
            id="finance_batch_processing",
            name="Finance Batch Processing",
            description="Template for batch processing financial data with daily schedules",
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
                    "schedule": {"cron": "0 2 * * *"},
                    "timeout": 3600
                },
                "technical_ingestion": {
                    "source": {
                        "type": "sql_server",
                        "connection": "finance_db"
                    },
                    "target": {
                        "type": "s3",
                        "bucket": "finance-data-lake"
                    }
                }
            },
            created_by="finance_team",
            created_at=datetime.now().isoformat()
        ),
        
        Template(
            id="healthcare_streaming",
            name="Healthcare Real-time Streaming",
            description="Template for real-time healthcare data streaming and processing",
            category="healthcare",
            industry="medical",
            use_case="real-time-streaming",
            template_data={
                "metadata": {
                    "api_version": "v1",
                    "kind": "DataContract",
                    "status": "active"
                },
                "scheduling": {
                    "scheduler": "kafka",
                    "schedule": {"type": "continuous"}
                },
                "functional_ingestion": {
                    "anonymization": {
                        "patient_id": "hash",
                        "ssn": "mask"
                    }
                }
            },
            created_by="healthcare_team",
            created_at=datetime.now().isoformat()
        ),
        
        Template(
            id="retail_analytics",
            name="Retail Analytics Dashboard",
            description="Template for retail analytics and customer insights",
            category="retail",
            industry="ecommerce",
            use_case="analytics-dashboard",
            template_data={
                "metadata": {
                    "api_version": "v1",
                    "kind": "DataContract",
                    "status": "active"
                },
                "scheduling": {
                    "scheduler": "airflow",
                    "schedule": {"cron": "0 */4 * * *"}
                }
            },
            created_by="analytics_team",
            created_at=datetime.now().isoformat()
        )
    ]
    
    return templates


def main():
    """Main demo function."""
    print("🏪 Template Storage Demo")
    print("=" * 50)
    
    # Create temporary storage
    with tempfile.TemporaryDirectory() as tmp_dir:
        print(f"📁 Using temporary directory: {tmp_dir}")
        
        # Initialize storage
        file_storage = LocalFileStorage(tmp_dir)
        template_storage = LocalTemplateStorage(file_storage, "templates")
        
        print("\n1️⃣ Creating and saving sample templates...")
        templates = create_sample_templates()
        
        for template in templates:
            template_id = template_storage.save_template(template)
            print(f"   ✅ Saved: {template_id} ({template.name})")
        
        print(f"\n2️⃣ Listing all templates...")
        all_templates = template_storage.list_templates()
        print(f"   📋 Found {len(all_templates)} templates:")
        for template in all_templates:
            print(f"      • {template.id}: {template.name} [{template.category}/{template.industry}]")
        
        print(f"\n3️⃣ Filtering templates by category...")
        finance_templates = template_storage.list_templates(category="finance")
        print(f"   💰 Finance templates ({len(finance_templates)}):")
        for template in finance_templates:
            print(f"      • {template.name}")
        
        healthcare_templates = template_storage.list_templates(category="healthcare")
        print(f"   🏥 Healthcare templates ({len(healthcare_templates)}):")
        for template in healthcare_templates:
            print(f"      • {template.name}")
        
        print(f"\n4️⃣ Filtering templates by industry...")
        banking_templates = template_storage.list_templates(industry="banking")
        print(f"   🏦 Banking industry templates ({len(banking_templates)}):")
        for template in banking_templates:
            print(f"      • {template.name}")
        
        print(f"\n5️⃣ Searching templates...")
        
        # Search by different criteria
        search_queries = [
            "batch",
            "streaming", 
            "analytics",
            "finance",
            "healthcare"
        ]
        
        for query in search_queries:
            results = template_storage.search_templates(query)
            print(f"   🔍 Search '{query}': {len(results)} results")
            for result in results[:2]:  # Show top 2 results
                print(f"      • Score {result.relevance_score:.1f}: {result.source}")
        
        print(f"\n6️⃣ Loading specific template...")
        template = template_storage.load_template("finance_batch_processing")
        print(f"   📄 Loaded: {template.name}")
        print(f"      Description: {template.description}")
        print(f"      Category: {template.category}")
        print(f"      Industry: {template.industry}")
        print(f"      Use Case: {template.use_case}")
        print(f"      Created by: {template.created_by}")
        
        print(f"\n7️⃣ Template metadata management...")
        metadata = template_storage._load_metadata()
        print(f"   📊 Metadata entries: {len(metadata)}")
        for template_id, meta in metadata.items():
            print(f"      • {template_id}: {meta.get('name')} (updated: {meta.get('updated_at', 'N/A')[:19]})")
        
        print(f"\n8️⃣ Deleting a template...")
        template_storage.delete_template("retail_analytics")
        print(f"   🗑️  Deleted: retail_analytics")
        
        remaining_templates = template_storage.list_templates()
        print(f"   📋 Remaining templates: {len(remaining_templates)}")
        
        print(f"\n✅ Demo completed successfully!")
        print(f"   📁 Template files were stored in organized category directories")
        print(f"   🔍 Search functionality works across all template fields")
        print(f"   📊 Metadata tracking enables efficient filtering and management")


if __name__ == "__main__":
    main()