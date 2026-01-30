"""Configuration for Python bridge (FastAPI).

Loads configuration from environment variables and backend config.
"""

import os
from pathlib import Path

# Add backend to path for imports
BACKEND_PATH = Path(__file__).parent.parent.parent / "backend"
import sys
sys.path.insert(0, str(BACKEND_PATH))

from backend.config import config as backend_config


class PythonBridgeConfig:
    """Python bridge configuration."""

    # Server
    HOST: str = os.getenv("PYTHON_BRIDGE_HOST", "localhost")
    PORT: int = int(os.getenv("PYTHON_BRIDGE_PORT", "8000"))
    RELOAD: bool = os.getenv("PYTHON_BRIDGE_RELOAD", "true").lower() == "true"
    WORKERS: int = int(os.getenv("PYTHON_BRIDGE_WORKERS", "1"))

    # Backend config
    BACKEND_CONFIG = backend_config

    # Logging
    LOG_LEVEL: str = "DEBUG" if backend_config.debug else "INFO"


config = PythonBridgeConfig()
