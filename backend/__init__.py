"""
ODCS Agent Guide - LLM-powered assistant for creating ODCS DataContracts.

This package provides an intelligent agent that guides users through the creation
of Open Data Contract Standard (ODCS) documents using AWS Bedrock and
Strands Agents framework.
"""

__version__ = "0.1.0"
__author__ = "ODCS Team"
__email__ = "odcs-team@example.com"

from .config import Config, get_config
from .models import DataContract, ValidationResult

__all__ = [
    "Config",
    "DataContract",
    "ValidationResult",
    "get_config",
]
