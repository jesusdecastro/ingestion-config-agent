"""
Pytest configuration and fixtures for ODCS Agent Guide tests.
"""

import pytest
from pathlib import Path
import tempfile
import shutil
from typing import Dict, Any

from odcs_agent.config import Config, Environment, StorageConfig, LLMConfig, RAGConfig
from odcs_agent.models import (
    ContractMetadata,
    SchedulingConfig,
    TechnicalIngestion,
    FunctionalIngestion,
    DataContract,
)


@pytest.fixture
def temp_dir():
    """Create a temporary directory for tests."""
    temp_path = Path(tempfile.mkdtemp())
    yield temp_path
    shutil.rmtree(temp_path)


@pytest.fixture
def test_config(temp_dir):
    """Create a test configuration."""
    storage_config = StorageConfig(type="local", local_path=temp_dir / "storage")

    llm_config = LLMConfig(
        provider="test", model_id="test-model", temperature=0.0, max_tokens=1000
    )

    rag_config = RAGConfig(
        vector_store_type="test",
        embedding_model="test-embeddings",
        knowledge_base_path=temp_dir / "knowledge_base",
    )

    return Config(
        environment=Environment.LOCAL,
        debug=True,
        storage=storage_config,
        llm=llm_config,
        rag=rag_config,
        project_root=temp_dir,
        data_dir=temp_dir / "data",
        templates_dir=temp_dir / "templates",
        knowledge_base_dir=temp_dir / "knowledge_base",
    )


@pytest.fixture
def sample_metadata() -> Dict[str, Any]:
    """Sample contract metadata for testing."""
    return {
        "api_version": "1.0.0",
        "kind": "DataContract",
        "id": "test-contract-001",
        "version": "1.0.0",
        "status": "active",
        "description": "Test data contract for unit testing",
        "tags": ["test", "sample"],
        "owner": "test-team",
        "contact": "test@example.com",
    }


@pytest.fixture
def sample_scheduling() -> Dict[str, Any]:
    """Sample scheduling configuration for testing."""
    return {
        "scheduler": "airflow",
        "schedule": {"frequency": "daily", "time": "02:00"},
        "timeout": 3600,
        "dependencies": {
            "upstream": ["data-ingestion-job"],
            "downstream": ["data-quality-check"],
        },
    }


@pytest.fixture
def sample_technical_ingestion() -> Dict[str, Any]:
    """Sample technical ingestion configuration for testing."""
    return {
        "environment": {"name": "production", "region": "us-east-1"},
        "source": {
            "type": "sql_server",
            "connection": {
                "host": "db.example.com",
                "database": "source_db",
                "schema": "dbo",
            },
        },
        "target": {
            "type": "s3",
            "bucket": "data-lake-bucket",
            "prefix": "raw/test-data/",
        },
    }


@pytest.fixture
def sample_functional_ingestion() -> Dict[str, Any]:
    """Sample functional ingestion configuration for testing."""
    return {
        "environment": {"name": "production", "compute": "databricks"},
        "ingestion": {"type": "snapshot", "mode": "full"},
        "source": {
            "format": "parquet",
            "location": "s3://data-lake-bucket/raw/test-data/",
        },
        "target": {"database": "analytics", "table": "test_table", "format": "delta"},
    }


@pytest.fixture
def sample_datacontract(
    sample_metadata,
    sample_scheduling,
    sample_technical_ingestion,
    sample_functional_ingestion,
) -> Dict[str, Any]:
    """Complete sample DataContract for testing."""
    return {
        "metadata": sample_metadata,
        "scheduling": sample_scheduling,
        "technical_ingestion": sample_technical_ingestion,
        "functional_ingestion": sample_functional_ingestion,
    }
