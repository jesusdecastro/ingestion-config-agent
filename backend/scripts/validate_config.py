"""Validate configuration on startup.

Checks that all required configuration is present and valid.
"""

import sys
from pathlib import Path

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from backend.config import config


def validate_config() -> bool:
    """Validate configuration.

    :returns: True if valid, False otherwise
    """
    errors = []

    # Check environment
    if config.environment not in ("local", "development", "staging", "production"):
        errors.append(
            f"Invalid ODCS_ENVIRONMENT: {config.environment}. "
            "Must be local, development, staging, or production"
        )

    # Check LLM configuration
    if not config.llm.model_id:
        errors.append("ODCS_LLM_MODEL_ID is required")

    if config.llm.temperature < 0 or config.llm.temperature > 1:
        errors.append(
            f"ODCS_LLM_TEMPERATURE must be between 0 and 1, got {config.llm.temperature}"
        )

    if config.llm.max_tokens < 1:
        errors.append(
            f"ODCS_LLM_MAX_TOKENS must be positive, got {config.llm.max_tokens}"
        )

    # Check AWS configuration
    if not config.aws.region:
        errors.append("AWS_REGION is required")

    # Check RAG configuration
    if config.rag.chunk_size < 1:
        errors.append(
            f"ODCS_CHUNK_SIZE must be positive, got {config.rag.chunk_size}"
        )

    if config.rag.search_k < 1:
        errors.append(
            f"ODCS_SEARCH_K must be positive, got {config.rag.search_k}"
        )

    # Check port configuration
    if config.python_bridge.port < 1 or config.python_bridge.port > 65535:
        errors.append(
            f"PYTHON_BRIDGE_PORT must be 1-65535, got {config.python_bridge.port}"
        )

    if config.api.port < 1 or config.api.port > 65535:
        errors.append(
            f"API_PORT must be 1-65535, got {config.api.port}"
        )

    if config.web.port < 1 or config.web.port > 65535:
        errors.append(
            f"WEB_PORT must be 1-65535, got {config.web.port}"
        )

    # Print results
    if errors:
        print("❌ Configuration validation failed:")
        for error in errors:
            print(f"  - {error}")
        return False

    print("✅ Configuration validation passed")
    print(f"   Environment: {config.environment}")
    print(f"   LLM: {config.llm.provider} ({config.llm.model_id})")
    print(f"   AWS Region: {config.aws.region}")
    print(f"   Python Bridge: {config.python_bridge.host}:{config.python_bridge.port}")
    print(f"   API: {config.api.host}:{config.api.port}")
    print(f"   Frontend: {config.web.host}:{config.web.port}")
    return True


if __name__ == "__main__":
    success = validate_config()
    sys.exit(0 if success else 1)
