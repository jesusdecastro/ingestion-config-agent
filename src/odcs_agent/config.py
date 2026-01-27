"""
Configuration management for ODCS Agent Guide.

Handles configuration for both local development and AWS deployment environments.
"""

import os
from enum import Enum
from pathlib import Path
from typing import Optional, Dict, Any

from pydantic import BaseModel, Field, validator
from dotenv import load_dotenv


class Environment(str, Enum):
    """Deployment environment types."""

    LOCAL = "local"
    AWS = "aws"
    DEVELOPMENT = "development"
    PRODUCTION = "production"


class StorageConfig(BaseModel):
    """Storage configuration for different environments."""

    type: str = Field(..., description="Storage type (local, s3)")
    local_path: Optional[Path] = Field(None, description="Local storage path")
    s3_bucket: Optional[str] = Field(None, description="S3 bucket name")
    s3_prefix: Optional[str] = Field(None, description="S3 key prefix")

    @validator("local_path", pre=True)
    def validate_local_path(cls, v):
        if v is not None:
            return Path(v)
        return v


class LLMConfig(BaseModel):
    """LLM configuration for Strands Agents."""

    provider: str = Field(default="bedrock", description="LLM provider")
    model_id: str = Field(default="eu.anthropic.claude-sonnet-4-5-20250929-v1:0")  # Claude Sonnet 4.5 Inference Profile
    temperature: float = Field(default=0.1, ge=0.0, le=2.0)
    max_tokens: int = Field(default=4096, gt=0)
    region: Optional[str] = Field(default="eu-west-1", description="AWS region - Ireland")
    
    # Strands Agent specific configuration
    agent_name: str = Field(default="ODCS-Agent", description="Agent name")
    system_prompt: Optional[str] = Field(None, description="System prompt for agent")
    conversation_history_size: int = Field(default=10, gt=0, description="Max conversation history")
    tool_timeout: int = Field(default=30, gt=0, description="Tool execution timeout in seconds")
    
    # Bedrock specific configuration
    bedrock_model_kwargs: Dict[str, Any] = Field(
        default_factory=lambda: {
            "max_tokens": 4096,
            "temperature": 0.1,
            "top_p": 0.9,
            "stop_sequences": []
        },
        description="Additional Bedrock model parameters"
    )


class RAGConfig(BaseModel):
    """RAG system configuration."""

    vector_store_type: str = Field(default="faiss", description="Vector store type")
    embedding_model: str = Field(
        default="sentence-transformers/all-MiniLM-L6-v2",
        description="Embedding model name",
    )
    chunk_size: int = Field(default=500, gt=0)
    chunk_overlap: int = Field(default=50, ge=0)
    search_k: int = Field(default=5, gt=0, description="Number of search results")
    knowledge_base_path: Optional[Path] = Field(None, description="Knowledge base path")

    @validator("knowledge_base_path", pre=True)
    def validate_knowledge_base_path(cls, v):
        if v is not None:
            return Path(v)
        return v


class StreamlitConfig(BaseModel):
    """Streamlit application configuration."""

    host: str = Field(default="localhost")
    port: int = Field(default=8501, gt=0, le=65535)
    debug: bool = Field(default=False)
    theme: str = Field(default="light", description="UI theme")
    page_title: str = Field(default="ODCS Agent Guide")
    page_icon: str = Field(default="📋")


class SecurityConfig(BaseModel):
    """Security configuration."""

    use_secrets_manager: bool = Field(default=False)
    secrets_manager_region: Optional[str] = Field(default="us-east-1")
    encryption_at_rest: bool = Field(default=True)
    encryption_in_transit: bool = Field(default=True)


class Config(BaseModel):
    """Main configuration class for ODCS Agent Guide."""

    environment: Environment = Field(default=Environment.LOCAL)
    debug: bool = Field(default=False)

    # Component configurations
    storage: StorageConfig
    llm: LLMConfig = Field(default_factory=LLMConfig)
    rag: RAGConfig = Field(default_factory=RAGConfig)
    streamlit: StreamlitConfig = Field(default_factory=StreamlitConfig)
    security: SecurityConfig = Field(default_factory=SecurityConfig)

    # Paths
    project_root: Path = Field(default_factory=lambda: Path.cwd())
    data_dir: Path = Field(default_factory=lambda: Path.cwd() / "data")
    templates_dir: Path = Field(
        default_factory=lambda: Path.cwd() / "data" / "templates"
    )
    knowledge_base_dir: Path = Field(
        default_factory=lambda: Path.cwd() / "data" / "knowledge_base"
    )

    class Config:
        use_enum_values = True

    @validator("data_dir", "templates_dir", "knowledge_base_dir", pre=True)
    def validate_paths(cls, v):
        if isinstance(v, str):
            return Path(v)
        return v

    def model_post_init(self, __context: Any) -> None:
        """Post-initialization setup."""
        # Create necessary directories
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.templates_dir.mkdir(parents=True, exist_ok=True)
        self.knowledge_base_dir.mkdir(parents=True, exist_ok=True)

    @classmethod
    def from_env(cls) -> "Config":
        """Create configuration from environment variables."""
        # Load .env file if it exists
        env_file = Path.cwd() / ".env"
        if env_file.exists():
            load_dotenv(env_file)

        # Determine environment
        env = Environment(os.getenv("ODCS_ENVIRONMENT", "local"))

        # Storage configuration based on environment
        if env == Environment.LOCAL:
            storage_config = StorageConfig(
                type="local", 
                local_path=Path.cwd() / "data" / "storage"
            )
        else:
            storage_config = StorageConfig(
                type="s3",
                s3_bucket=os.getenv("ODCS_S3_BUCKET"),
                s3_prefix=os.getenv("ODCS_S3_PREFIX", "odcs-agent"),
            )

        # LLM configuration
        llm_config = LLMConfig(
            provider=os.getenv("ODCS_LLM_PROVIDER", "bedrock"),
            model_id=os.getenv(
                "ODCS_LLM_MODEL_ID", "eu.anthropic.claude-sonnet-4-5-20250929-v1:0"  # Claude Sonnet 4.5 Inference Profile
            ),
            temperature=float(os.getenv("ODCS_LLM_TEMPERATURE", "0.1")),
            max_tokens=int(os.getenv("ODCS_LLM_MAX_TOKENS", "4096")),
            region=os.getenv("AWS_REGION", "eu-west-1"),  # Default to Ireland
            agent_name=os.getenv("ODCS_AGENT_NAME", "ODCS-Agent"),
            conversation_history_size=int(os.getenv("ODCS_CONVERSATION_HISTORY_SIZE", "10")),
            tool_timeout=int(os.getenv("ODCS_TOOL_TIMEOUT", "30")),
        )

        # RAG configuration
        rag_config = RAGConfig(
            vector_store_type=os.getenv("ODCS_VECTOR_STORE", "faiss"),
            embedding_model=os.getenv(
                "ODCS_EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2"
            ),
            chunk_size=int(os.getenv("ODCS_CHUNK_SIZE", "500")),
            chunk_overlap=int(os.getenv("ODCS_CHUNK_OVERLAP", "50")),
            search_k=int(os.getenv("ODCS_SEARCH_K", "5")),
            knowledge_base_path=Path.cwd() / "data" / "knowledge_base",
        )

        # Streamlit configuration
        streamlit_config = StreamlitConfig(
            host=os.getenv("STREAMLIT_HOST", "localhost"),
            port=int(os.getenv("STREAMLIT_PORT", "8501")),
            debug=os.getenv("STREAMLIT_DEBUG", "false").lower() == "true",
            theme=os.getenv("STREAMLIT_THEME", "light"),
            page_title=os.getenv("STREAMLIT_PAGE_TITLE", "ODCS Agent Guide"),
            page_icon=os.getenv("STREAMLIT_PAGE_ICON", "📋"),
        )

        # Security configuration
        security_config = SecurityConfig(
            use_secrets_manager=os.getenv("USE_SECRETS_MANAGER", "false").lower()
            == "true",
            secrets_manager_region=os.getenv("SECRETS_MANAGER_REGION", "eu-west-1"),  # Ireland
            encryption_at_rest=os.getenv("ENCRYPTION_AT_REST", "true").lower()
            == "true",
            encryption_in_transit=os.getenv("ENCRYPTION_IN_TRANSIT", "true").lower()
            == "true",
        )

        return cls(
            environment=env,
            debug=os.getenv("DEBUG", "false").lower() == "true",
            storage=storage_config,
            llm=llm_config,
            rag=rag_config,
            streamlit=streamlit_config,
            security=security_config,
        )


# Global configuration instance
_config: Optional[Config] = None


def get_config() -> Config:
    """Get the global configuration instance."""
    global _config
    if _config is None:
        _config = Config.from_env()
    return _config


def set_config(config: Config) -> None:
    """Set the global configuration instance."""
    global _config
    _config = config
