"""Centralized configuration management for ODCS Agent.

Loads configuration from environment variables with sensible defaults.
All configuration is defined here to avoid hardcoding throughout the codebase.
"""

import os
from dataclasses import dataclass
from typing import Literal


@dataclass(frozen=True)
class LLMConfig:
    """LLM provider configuration."""

    provider: Literal["bedrock", "openai", "anthropic"] = os.getenv(
        "ODCS_LLM_PROVIDER", "bedrock"
    )
    model_id: str = os.getenv(
        "ODCS_LLM_MODEL_ID",
        "eu.anthropic.claude-sonnet-4-5-20250929-v1:0",
    )
    temperature: float = float(os.getenv("ODCS_LLM_TEMPERATURE", "0.3"))
    max_tokens: int = int(os.getenv("ODCS_LLM_MAX_TOKENS", "4096"))


@dataclass(frozen=True)
class AgentConfig:
    """Strands Agent configuration."""

    name: str = os.getenv("ODCS_AGENT_NAME", "ODCS-Agent")
    conversation_history_size: int = int(
        os.getenv("ODCS_CONVERSATION_HISTORY_SIZE", "10")
    )
    tool_timeout: int = int(os.getenv("ODCS_TOOL_TIMEOUT", "30"))


@dataclass(frozen=True)
class AWSConfig:
    """AWS configuration."""

    region: str = os.getenv("AWS_REGION", "eu-west-1")
    profile: str = os.getenv("AWS_PROFILE", "tribu-aws")
    sso_profile: str = os.getenv("AWS_SSO_PROFILE", "GR_Data")
    s3_bucket: str = os.getenv("ODCS_S3_BUCKET", "")
    s3_prefix: str = os.getenv("ODCS_S3_PREFIX", "odcs-agent")
    bedrock_region: str = os.getenv("ODCS_BEDROCK_REGION", "eu-west-1")


@dataclass(frozen=True)
class RAGConfig:
    """RAG system configuration."""

    vector_store: Literal["faiss", "pinecone", "weaviate"] = os.getenv(
        "ODCS_VECTOR_STORE", "faiss"
    )
    embedding_model: str = os.getenv(
        "ODCS_EMBEDDING_MODEL",
        "bedrock-titan",
    )
    embedding_dimension: int = int(os.getenv("ODCS_EMBEDDING_DIMENSION", "1536"))
    chunk_size: int = int(os.getenv("ODCS_CHUNK_SIZE", "500"))
    chunk_overlap: int = int(os.getenv("ODCS_CHUNK_OVERLAP", "50"))
    search_k: int = int(os.getenv("ODCS_SEARCH_K", "5"))


@dataclass(frozen=True)
class APIConfig:
    """API server configuration."""

    host: str = os.getenv("API_HOST", "localhost")
    port: int = int(os.getenv("API_PORT", "3000"))
    python_bridge_url: str = os.getenv(
        "PYTHON_BRIDGE_URL", "http://localhost:8000"
    )
    python_bridge_timeout: int = int(
        os.getenv("PYTHON_BRIDGE_TIMEOUT", "30")
    )


@dataclass(frozen=True)
class PythonBridgeConfig:
    """Python bridge (FastAPI) configuration."""

    host: str = os.getenv("PYTHON_BRIDGE_HOST", "localhost")
    port: int = int(os.getenv("PYTHON_BRIDGE_PORT", "8000"))
    reload: bool = os.getenv("PYTHON_BRIDGE_RELOAD", "true").lower() == "true"
    workers: int = int(os.getenv("PYTHON_BRIDGE_WORKERS", "1"))


@dataclass(frozen=True)
class WebConfig:
    """React frontend configuration."""

    host: str = os.getenv("WEB_HOST", "localhost")
    port: int = int(os.getenv("WEB_PORT", "5173"))
    api_url: str = os.getenv("VITE_API_URL", "http://localhost:3000")


@dataclass(frozen=True)
class SecurityConfig:
    """Security configuration."""

    use_secrets_manager: bool = (
        os.getenv("USE_SECRETS_MANAGER", "false").lower() == "true"
    )
    secrets_manager_region: str = os.getenv(
        "SECRETS_MANAGER_REGION", "eu-west-1"
    )
    encryption_at_rest: bool = (
        os.getenv("ENCRYPTION_AT_REST", "true").lower() == "true"
    )
    encryption_in_transit: bool = (
        os.getenv("ENCRYPTION_IN_TRANSIT", "true").lower() == "true"
    )


@dataclass(frozen=True)
class AppConfig:
    """Main application configuration."""

    environment: Literal["local", "development", "staging", "production"] = (
        os.getenv("ODCS_ENVIRONMENT", "local")
    )
    debug: bool = os.getenv("DEBUG", "false").lower() == "true"

    # Sub-configurations
    llm: LLMConfig = LLMConfig()
    agent: AgentConfig = AgentConfig()
    aws: AWSConfig = AWSConfig()
    rag: RAGConfig = RAGConfig()
    api: APIConfig = APIConfig()
    python_bridge: PythonBridgeConfig = PythonBridgeConfig()
    web: WebConfig = WebConfig()
    security: SecurityConfig = SecurityConfig()

    @property
    def is_production(self) -> bool:
        """Check if running in production."""
        return self.environment == "production"

    @property
    def is_local(self) -> bool:
        """Check if running locally."""
        return self.environment == "local"

    @property
    def knowledge_base_dir(self) -> str:
        """Get knowledge base directory path."""
        return os.getenv("ODCS_KNOWLEDGE_BASE_DIR", "data/knowledge_base")

    @property
    def templates_dir(self) -> str:
        """Get templates directory path."""
        return os.getenv("ODCS_TEMPLATES_DIR", "data/templates")


# Global configuration instance
config = AppConfig()
