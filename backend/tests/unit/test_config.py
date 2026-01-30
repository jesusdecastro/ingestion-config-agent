"""
Unit tests for configuration management.
"""

import os
from pathlib import Path
from unittest.mock import patch

import pytest

from backend.config import Config, Environment, get_config, set_config


class TestConfig:
    """Test configuration management."""

    def test_config_creation_with_defaults(self, temp_dir):
        """Test creating configuration with default values."""
        from backend.config import LLMConfig, StorageConfig

        storage_config = StorageConfig(type="local", local_path=temp_dir / "storage")

        config = Config(
            environment=Environment.LOCAL, storage=storage_config, project_root=temp_dir
        )

        assert config.environment == Environment.LOCAL
        assert config.storage.type == "local"
        assert config.llm.provider == "bedrock"
        assert config.llm.temperature == 0.1
        assert config.debug is False

    def test_config_from_env_local(self, temp_dir):
        """Test configuration creation from environment variables for local environment."""
        env_vars = {
            "ODCS_ENVIRONMENT": "local",
            "DEBUG": "true",
            "ODCS_LLM_TEMPERATURE": "0.5",
            "ODCS_LLM_MAX_TOKENS": "2048",
        }

        with patch.dict(os.environ, env_vars, clear=False):
            with patch("backend.config.Path.cwd", return_value=temp_dir):
                config = Config.from_env()

        assert config.environment == Environment.LOCAL
        assert config.debug is True
        assert config.llm.temperature == 0.5
        assert config.llm.max_tokens == 2048
        assert config.storage.type == "local"

    def test_config_from_env_aws(self, temp_dir):
        """Test configuration creation from environment variables for AWS environment."""
        env_vars = {
            "ODCS_ENVIRONMENT": "aws",
            "ODCS_S3_BUCKET": "test-bucket",
            "ODCS_S3_PREFIX": "test-prefix",
            "AWS_REGION": "us-west-2",
        }

        with patch.dict(os.environ, env_vars, clear=False):
            with patch("backend.config.Path.cwd", return_value=temp_dir):
                config = Config.from_env()

        assert config.environment == Environment.AWS
        assert config.storage.type == "s3"
        assert config.storage.s3_bucket == "test-bucket"
        assert config.storage.s3_prefix == "test-prefix"
        assert config.llm.region == "us-west-2"

    def test_config_directory_creation(self, temp_dir):
        """Test that configuration creates necessary directories."""
        from backend.config import StorageConfig

        storage_config = StorageConfig(type="local", local_path=temp_dir / "storage")

        config = Config(
            environment=Environment.LOCAL,
            storage=storage_config,
            project_root=temp_dir,
            data_dir=temp_dir / "test_data",
            templates_dir=temp_dir / "test_templates",
            knowledge_base_dir=temp_dir / "test_kb",
        )

        # Directories should be created during post_init
        assert config.data_dir.exists()
        assert config.templates_dir.exists()
        assert config.knowledge_base_dir.exists()

    def test_global_config_management(self, test_config):
        """Test global configuration getter and setter."""
        # Set a test configuration
        set_config(test_config)

        # Get the configuration
        retrieved_config = get_config()

        assert retrieved_config == test_config
        assert retrieved_config.environment == Environment.LOCAL

    def test_config_validation_errors(self):
        """Test configuration validation with invalid values."""
        from pydantic import ValidationError

        from backend.config import LLMConfig

        # Test invalid temperature
        with pytest.raises(ValidationError):
            LLMConfig(temperature=3.0)  # Should be <= 2.0

        # Test invalid max_tokens
        with pytest.raises(ValidationError):
            LLMConfig(max_tokens=0)  # Should be > 0

    def test_storage_config_validation(self, temp_dir):
        """Test storage configuration validation."""
        from backend.config import StorageConfig

        # Valid local storage config
        local_config = StorageConfig(type="local", local_path=temp_dir / "storage")
        assert local_config.type == "local"
        assert isinstance(local_config.local_path, Path)

        # Valid S3 storage config
        s3_config = StorageConfig(
            type="s3", s3_bucket="test-bucket", s3_prefix="test-prefix"
        )
        assert s3_config.type == "s3"
        assert s3_config.s3_bucket == "test-bucket"
