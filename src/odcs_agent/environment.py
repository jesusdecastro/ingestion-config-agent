"""Environment validation and setup for ODCS Agent with Strands integration."""

import sys
import subprocess
import importlib.util
from pathlib import Path
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass
from enum import Enum
import logging

logger = logging.getLogger(__name__)


class ValidationStatus(Enum):
    """Environment validation status."""
    
    VALID = "valid"
    WARNING = "warning"
    ERROR = "error"


@dataclass
class ValidationResult:
    """Result of environment validation check."""
    
    status: ValidationStatus
    message: str
    details: Optional[str] = None
    fix_suggestion: Optional[str] = None


class EnvironmentValidator:
    """Validates Python environment for ODCS Agent with Strands integration."""
    
    REQUIRED_PYTHON_VERSION = (3, 11)
    REQUIRED_PACKAGES = [
        "pydantic",
        "streamlit", 
        "boto3",
        "hypothesis",
        "python-dotenv",
    ]
    OPTIONAL_PACKAGES = [
        "strands-agents",
    ]
    
    def __init__(self) -> None:
        """Initialize environment validator."""
        self.results: List[ValidationResult] = []
    
    def validate_python_version(self) -> ValidationResult:
        """Validate Python version meets minimum requirements."""
        current_version = sys.version_info[:2]
        
        if current_version >= self.REQUIRED_PYTHON_VERSION:
            return ValidationResult(
                status=ValidationStatus.VALID,
                message=f"Python {current_version[0]}.{current_version[1]} meets requirement (>= {self.REQUIRED_PYTHON_VERSION[0]}.{self.REQUIRED_PYTHON_VERSION[1]})"
            )
        else:
            return ValidationResult(
                status=ValidationStatus.ERROR,
                message=f"Python {current_version[0]}.{current_version[1]} is below minimum requirement",
                details=f"Required: Python >= {self.REQUIRED_PYTHON_VERSION[0]}.{self.REQUIRED_PYTHON_VERSION[1]}, Found: {current_version[0]}.{current_version[1]}",
                fix_suggestion="Install Python 3.11+ using pyenv, conda, or system package manager"
            )
    
    def validate_virtual_environment(self) -> ValidationResult:
        """Validate virtual environment is active and properly isolated."""
        # Check if we're in a virtual environment
        in_venv = (
            hasattr(sys, 'real_prefix') or 
            (hasattr(sys, 'base_prefix') and sys.base_prefix != sys.prefix)
        )
        
        if in_venv:
            venv_path = sys.prefix
            return ValidationResult(
                status=ValidationStatus.VALID,
                message="Virtual environment is active",
                details=f"Environment path: {venv_path}"
            )
        else:
            return ValidationResult(
                status=ValidationStatus.WARNING,
                message="No virtual environment detected",
                details="Running in system Python environment",
                fix_suggestion="Create and activate a virtual environment: python -m venv venv && source venv/bin/activate (Linux/Mac) or venv\\Scripts\\activate (Windows)"
            )
    
    def validate_package_installation(self, package_name: str, required: bool = True) -> ValidationResult:
        """Validate that a package is installed and importable."""
        try:
            spec = importlib.util.find_spec(package_name)
            if spec is None:
                status = ValidationStatus.ERROR if required else ValidationStatus.WARNING
                message = f"Package '{package_name}' not found"
                fix_suggestion = f"Install with: pip install {package_name}"
                
                return ValidationResult(
                    status=status,
                    message=message,
                    fix_suggestion=fix_suggestion
                )
            
            # Try to import the package
            module = importlib.import_module(package_name)
            version = getattr(module, '__version__', 'unknown')
            
            return ValidationResult(
                status=ValidationStatus.VALID,
                message=f"Package '{package_name}' is available",
                details=f"Version: {version}"
            )
            
        except ImportError as e:
            status = ValidationStatus.ERROR if required else ValidationStatus.WARNING
            return ValidationResult(
                status=status,
                message=f"Package '{package_name}' import failed",
                details=str(e),
                fix_suggestion=f"Reinstall with: pip install --force-reinstall {package_name}"
            )
    
    def validate_strands_agent_sdk(self) -> ValidationResult:
        """Validate Strands Agent SDK with Bedrock provider support."""
        try:
            # Check if strands-agents is available
            import strands_agents
            
            # Try to import Bedrock provider
            try:
                from strands_agents.providers import BedrockProvider
                return ValidationResult(
                    status=ValidationStatus.VALID,
                    message="Strands Agent SDK with Bedrock provider is available",
                    details=f"Version: {getattr(strands_agents, '__version__', 'unknown')}"
                )
            except ImportError:
                return ValidationResult(
                    status=ValidationStatus.ERROR,
                    message="Strands Agent SDK found but Bedrock provider not available",
                    details="Bedrock provider may not be installed",
                    fix_suggestion="Install with Bedrock support: pip install 'strands-agents[bedrock]'"
                )
                
        except ImportError:
            return ValidationResult(
                status=ValidationStatus.ERROR,
                message="Strands Agent SDK not found",
                fix_suggestion="Install with: pip install 'strands-agents[bedrock]'"
            )
    
    def validate_aws_credentials(self) -> ValidationResult:
        """Validate AWS credentials are configured for Bedrock access."""
        try:
            import boto3
            from botocore.exceptions import NoCredentialsError, PartialCredentialsError
            
            # Try to create a Bedrock client
            try:
                session = boto3.Session()
                credentials = session.get_credentials()
                
                if credentials is None:
                    return ValidationResult(
                        status=ValidationStatus.WARNING,
                        message="No AWS credentials found",
                        fix_suggestion="Configure AWS credentials using 'aws configure' or environment variables"
                    )
                
                # Test if credentials work by creating a client
                bedrock_client = session.client('bedrock-runtime', region_name='us-east-1')
                
                return ValidationResult(
                    status=ValidationStatus.VALID,
                    message="AWS credentials are configured",
                    details=f"Access Key ID: {credentials.access_key[:8]}..."
                )
                
            except (NoCredentialsError, PartialCredentialsError) as e:
                return ValidationResult(
                    status=ValidationStatus.WARNING,
                    message="AWS credentials configuration issue",
                    details=str(e),
                    fix_suggestion="Configure AWS credentials using 'aws configure' or set AWS_ACCESS_KEY_ID and AWS_SECRET_ACCESS_KEY environment variables"
                )
                
        except ImportError:
            return ValidationResult(
                status=ValidationStatus.ERROR,
                message="boto3 not available for AWS credential validation",
                fix_suggestion="Install boto3: pip install boto3"
            )
    
    def validate_project_structure(self) -> ValidationResult:
        """Validate project directory structure is correct."""
        project_root = Path.cwd()
        required_dirs = [
            "src/odcs_agent",
            "src/odcs_agent/models",
            "src/odcs_agent/agent", 
            "src/odcs_agent/templates",
            "src/odcs_agent/rag",
            "src/odcs_agent/storage",
            "data",
            "tests"
        ]
        
        missing_dirs = []
        for dir_path in required_dirs:
            full_path = project_root / dir_path
            if not full_path.exists():
                missing_dirs.append(dir_path)
        
        if missing_dirs:
            return ValidationResult(
                status=ValidationStatus.WARNING,
                message="Some project directories are missing",
                details=f"Missing: {', '.join(missing_dirs)}",
                fix_suggestion="Create missing directories or run from correct project root"
            )
        
        return ValidationResult(
            status=ValidationStatus.VALID,
            message="Project structure is valid"
        )
    
    def run_full_validation(self) -> List[ValidationResult]:
        """Run complete environment validation."""
        self.results = []
        
        # Core validations
        self.results.append(self.validate_python_version())
        self.results.append(self.validate_virtual_environment())
        self.results.append(self.validate_project_structure())
        
        # Package validations
        for package in self.REQUIRED_PACKAGES:
            self.results.append(self.validate_package_installation(package, required=True))
        
        for package in self.OPTIONAL_PACKAGES:
            self.results.append(self.validate_package_installation(package, required=False))
        
        # Specialized validations
        self.results.append(self.validate_strands_agent_sdk())
        self.results.append(self.validate_aws_credentials())
        
        return self.results
    
    def get_validation_summary(self) -> Dict[str, int]:
        """Get summary of validation results."""
        summary = {
            "valid": 0,
            "warning": 0, 
            "error": 0,
            "total": len(self.results)
        }
        
        for result in self.results:
            summary[result.status.value] += 1
        
        return summary
    
    def has_critical_errors(self) -> bool:
        """Check if there are any critical errors that prevent operation."""
        return any(result.status == ValidationStatus.ERROR for result in self.results)
    
    def print_validation_report(self) -> None:
        """Print a formatted validation report."""
        print("\n" + "="*60)
        print("ODCS Agent Environment Validation Report")
        print("="*60)
        
        for result in self.results:
            status_symbol = {
                ValidationStatus.VALID: "✅",
                ValidationStatus.WARNING: "⚠️", 
                ValidationStatus.ERROR: "❌"
            }[result.status]
            
            print(f"\n{status_symbol} {result.message}")
            
            if result.details:
                print(f"   Details: {result.details}")
            
            if result.fix_suggestion:
                print(f"   Fix: {result.fix_suggestion}")
        
        summary = self.get_validation_summary()
        print(f"\n" + "-"*60)
        print(f"Summary: {summary['valid']} valid, {summary['warning']} warnings, {summary['error']} errors")
        
        if self.has_critical_errors():
            print("\n❌ Critical errors found. Please fix before proceeding.")
        else:
            print("\n✅ Environment validation passed!")


def validate_environment() -> bool:
    """Convenience function to validate environment and return success status."""
    validator = EnvironmentValidator()
    validator.run_full_validation()
    validator.print_validation_report()
    
    return not validator.has_critical_errors()


if __name__ == "__main__":
    # Allow running as script for testing
    success = validate_environment()
    sys.exit(0 if success else 1)