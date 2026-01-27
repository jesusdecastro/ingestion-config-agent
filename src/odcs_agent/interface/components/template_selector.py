"""
Template selector for ODCS contracts.

Provides pre-built templates for common use cases.
"""

import streamlit as st
from typing import Dict, Any, Optional
from pathlib import Path
import yaml


def render_template_selector(storage_path: str) -> Optional[Dict[str, Any]]:
    """Render template selection dialog.
    
    :param storage_path: Workspace storage path
    :returns: Selected template data or None
    """
    st.markdown("### Choose a Template")
    
    templates = _get_available_templates(storage_path)
    
    # Template categories
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### Quick Start")
        
        if st.button("Blank Contract", use_container_width=True):
            return _get_blank_template()
        
        if st.button("Basic Template", use_container_width=True):
            return _get_basic_template()
        
        if st.button("Complete Example", use_container_width=True):
            return _get_complete_template()
    
    with col2:
        st.markdown("#### Use Cases")
        
        if st.button("Batch Processing", use_container_width=True):
            return _get_batch_template()
        
        if st.button("Real-time Streaming", use_container_width=True):
            return _get_streaming_template()
        
        if st.button("Incremental Load", use_container_width=True):
            return _get_incremental_template()
    
    # Custom templates
    if templates:
        st.markdown("---")
        st.markdown("#### Your Templates")
        
        for template in templates:
            if st.button(template['name'], use_container_width=True):
                return template['data']
    
    return None


def _get_available_templates(storage_path: str) -> list:
    """Load custom templates from storage."""
    templates_dir = Path(storage_path) / "templates"
    templates = []
    
    if not templates_dir.exists():
        return templates
    
    for template_file in templates_dir.glob("*.yaml"):
        try:
            data = yaml.safe_load(template_file.read_text())
            templates.append({
                "name": template_file.stem,
                "data": data
            })
        except Exception:
            continue
    
    return templates


def _get_blank_template() -> Dict[str, Any]:
    """Get blank template with minimal structure."""
    content = {
        "metadata": {
            "api_version": "v1",
            "kind": "DataContract",
            "id": "",
            "version": "1.0.0",
            "owner": "",
            "contact": "",
            "description": ""
        },
        "scheduling": {},
        "technical_ingestion": {},
        "functional_ingestion": {},
        "anonymization": {}
    }
    
    return {
        "name": "Blank Contract",
        "content": content
    }


def _get_basic_template() -> Dict[str, Any]:
    """Get basic template with common fields."""
    content = {
        "metadata": {
            "api_version": "v1",
            "kind": "DataContract",
            "id": "my-datacontract",
            "version": "1.0.0",
            "owner": "data-engineering-team",
            "contact": "data-team@company.com",
            "description": "DataContract for processing business data",
            "status": "draft",
            "tags": ["batch", "analytics"]
        },
        "scheduling": {
            "scheduler": "airflow",
            "schedule_frequency": "daily",
            "schedule_time": "02:00",
            "timeout": 60,
            "retry_count": 3
        },
        "technical_ingestion": {
            "source_type": "sql-server",
            "source_host": "database.company.com",
            "source_database": "production_db",
            "target_type": "s3",
            "target_path": "s3://my-bucket/raw-data/"
        },
        "functional_ingestion": {
            "ingestion_type": "snapshot",
            "ingestion_mode": "full",
            "output_format": "parquet",
            "output_path": "s3://my-bucket/processed-data/"
        },
        "anonymization": {
            "enable_anonymization": False
        }
    }
    
    return {
        "name": "Basic Template",
        "content": content
    }


def _get_complete_template() -> Dict[str, Any]:
    """Get complete template with all sections filled."""
    content = {
        "metadata": {
            "api_version": "v1",
            "kind": "DataContract",
            "id": "customer-data-pipeline",
            "version": "1.0.0",
            "owner": "data-engineering-team",
            "contact": "data-team@company.com",
            "description": "Complete customer data processing pipeline with anonymization",
            "status": "active",
            "tags": ["customer-data", "pii", "batch", "analytics"]
        },
        "scheduling": {
            "scheduler": "airflow",
            "schedule_frequency": "daily",
            "schedule_time": "02:00",
            "timeout": 120,
            "retry_count": 3,
            "dependencies": ["upstream-pipeline"]
        },
        "technical_ingestion": {
            "source_type": "postgresql",
            "source_host": "prod-db.company.com",
            "source_database": "customers",
            "source_schema": "public",
            "source_table": "customer_data",
            "target_type": "s3",
            "target_path": "s3://data-lake/raw/customers/",
            "target_format": "parquet"
        },
        "functional_ingestion": {
            "ingestion_type": "accumulation",
            "ingestion_mode": "incremental",
            "incremental_key": "updated_at",
            "output_format": "delta",
            "output_path": "s3://data-lake/processed/customers/",
            "partitioning": ["year", "month", "day"]
        },
        "anonymization": {
            "enable_anonymization": True,
            "default_method": "hashing",
            "fields": [
                {
                    "name": "email",
                    "method": "hashing",
                    "algorithm": "sha256"
                },
                {
                    "name": "phone",
                    "method": "masking",
                    "pattern": "XXX-XXX-####"
                },
                {
                    "name": "ssn",
                    "method": "encryption",
                    "key_id": "customer-data-key"
                }
            ]
        }
    }
    
    return {
        "name": "Complete Example",
        "content": content
    }


def _get_batch_template() -> Dict[str, Any]:
    """Get template for batch processing."""
    content = {
        "metadata": {
            "api_version": "v1",
            "kind": "DataContract",
            "id": "batch-processing-pipeline",
            "version": "1.0.0",
            "owner": "data-engineering-team",
            "contact": "data-team@company.com",
            "description": "Batch processing pipeline for daily data loads",
            "tags": ["batch", "daily"]
        },
        "scheduling": {
            "scheduler": "airflow",
            "schedule_frequency": "daily",
            "schedule_time": "01:00",
            "timeout": 180,
            "retry_count": 3
        },
        "technical_ingestion": {
            "source_type": "sql-server",
            "source_host": "prod-db.company.com",
            "source_database": "transactions",
            "target_type": "s3",
            "target_path": "s3://data-lake/raw/transactions/"
        },
        "functional_ingestion": {
            "ingestion_type": "snapshot",
            "ingestion_mode": "full",
            "output_format": "parquet",
            "output_path": "s3://data-lake/processed/transactions/"
        },
        "anonymization": {
            "enable_anonymization": False
        }
    }
    
    return {
        "name": "Batch Processing",
        "content": content
    }


def _get_streaming_template() -> Dict[str, Any]:
    """Get template for real-time streaming."""
    content = {
        "metadata": {
            "api_version": "v1",
            "kind": "DataContract",
            "id": "streaming-pipeline",
            "version": "1.0.0",
            "owner": "data-engineering-team",
            "contact": "data-team@company.com",
            "description": "Real-time streaming data pipeline",
            "tags": ["streaming", "real-time"]
        },
        "scheduling": {
            "scheduler": "databricks",
            "schedule_frequency": "continuous",
            "timeout": 0,
            "retry_count": 5
        },
        "technical_ingestion": {
            "source_type": "kafka",
            "source_host": "kafka.company.com:9092",
            "source_topic": "events",
            "target_type": "delta",
            "target_path": "s3://data-lake/streaming/events/"
        },
        "functional_ingestion": {
            "ingestion_type": "accumulation",
            "ingestion_mode": "incremental",
            "output_format": "delta",
            "output_path": "s3://data-lake/processed/events/",
            "streaming": True
        },
        "anonymization": {
            "enable_anonymization": False
        }
    }
    
    return {
        "name": "Real-time Streaming",
        "content": content
    }


def _get_incremental_template() -> Dict[str, Any]:
    """Get template for incremental loads."""
    content = {
        "metadata": {
            "api_version": "v1",
            "kind": "DataContract",
            "id": "incremental-load-pipeline",
            "version": "1.0.0",
            "owner": "data-engineering-team",
            "contact": "data-team@company.com",
            "description": "Incremental data load pipeline",
            "tags": ["incremental", "batch"]
        },
        "scheduling": {
            "scheduler": "airflow",
            "schedule_frequency": "hourly",
            "timeout": 60,
            "retry_count": 3
        },
        "technical_ingestion": {
            "source_type": "postgresql",
            "source_host": "prod-db.company.com",
            "source_database": "orders",
            "target_type": "s3",
            "target_path": "s3://data-lake/raw/orders/"
        },
        "functional_ingestion": {
            "ingestion_type": "accumulation",
            "ingestion_mode": "incremental",
            "incremental_key": "updated_at",
            "output_format": "delta",
            "output_path": "s3://data-lake/processed/orders/",
            "merge_strategy": "upsert"
        },
        "anonymization": {
            "enable_anonymization": False
        }
    }
    
    return {
        "name": "Incremental Load",
        "content": content
    }
