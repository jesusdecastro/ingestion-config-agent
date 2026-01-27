#!/usr/bin/env python3
"""Setup script for ODCS Agent local development environment."""

import sys
import subprocess
import os
from pathlib import Path
from typing import List, Optional
import argparse

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from odcs_agent.environment import EnvironmentValidator, ValidationStatus


class EnvironmentSetup:
    """Handles automated environment setup for ODCS Agent."""
    
    def __init__(self, force: bool = False, verbose: bool = False) -> None:
        """Initialize environment setup.
        
        :param force: Force reinstallation of packages
        :param verbose: Enable verbose output
        """
        self.force = force
        self.verbose = verbose
        self.project_root = Path(__file__).parent.parent
    
    def log(self, message: str) -> None:
        """Log message if verbose mode is enabled."""
        if self.verbose:
            print(f"[SETUP] {message}")
    
    def run_command(self, command: List[str], check: bool = True) -> subprocess.CompletedProcess:
        """Run a shell command with error handling."""
        self.log(f"Running: {' '.join(command)}")
        
        try:
            result = subprocess.run(
                command,
                capture_output=True,
                text=True,
                check=check,
                cwd=self.project_root
            )
            
            if self.verbose and result.stdout:
                print(result.stdout)
            
            return result
            
        except subprocess.CalledProcessError as e:
            print(f"❌ Command failed: {' '.join(command)}")
            print(f"Error: {e.stderr}")
            raise
    
    def check_python_version(self) -> bool:
        """Check if Python version meets requirements."""
        version = sys.version_info
        if version < (3, 11):
            print(f"❌ Python {version.major}.{version.minor} is too old. Python 3.11+ required.")
            print("Please install Python 3.11+ and try again.")
            return False
        
        print(f"✅ Python {version.major}.{version.minor}.{version.micro} meets requirements")
        return True
    
    def setup_virtual_environment(self) -> bool:
        """Set up virtual environment if not already active."""
        # Check if already in virtual environment
        in_venv = (
            hasattr(sys, 'real_prefix') or 
            (hasattr(sys, 'base_prefix') and sys.base_prefix != sys.prefix)
        )
        
        if in_venv:
            print("✅ Virtual environment is already active")
            return True
        
        venv_path = self.project_root / "venv"
        
        if not venv_path.exists():
            print("📦 Creating virtual environment...")
            self.run_command([sys.executable, "-m", "venv", str(venv_path)])
        
        print("⚠️  Virtual environment created but not activated.")
        print("Please activate it manually:")
        
        if os.name == 'nt':  # Windows
            print(f"   {venv_path}\\Scripts\\activate")
        else:  # Unix/Linux/Mac
            print(f"   source {venv_path}/bin/activate")
        
        print("Then run this setup script again.")
        return False
    
    def install_dependencies(self) -> bool:
        """Install required dependencies."""
        print("📦 Installing dependencies...")
        
        # Install core dependencies
        pip_args = [sys.executable, "-m", "pip", "install"]
        
        if self.force:
            pip_args.append("--force-reinstall")
        
        # Install from pyproject.toml
        pip_args.extend(["-e", "."])
        
        try:
            self.run_command(pip_args)
            print("✅ Core dependencies installed")
        except subprocess.CalledProcessError:
            print("❌ Failed to install core dependencies")
            return False
        
        # Install AWS/Strands dependencies
        try:
            aws_args = [sys.executable, "-m", "pip", "install"]
            if self.force:
                aws_args.append("--force-reinstall")
            aws_args.extend(["-e", ".[aws]"])
            
            self.run_command(aws_args)
            print("✅ AWS/Strands dependencies installed")
        except subprocess.CalledProcessError:
            print("⚠️  Failed to install AWS/Strands dependencies")
            print("You can install them later with: pip install -e .[aws]")
        
        return True
    
    def create_env_file(self) -> None:
        """Create .env file from template if it doesn't exist."""
        env_file = self.project_root / ".env"
        env_example = self.project_root / ".env.example"
        
        if env_file.exists():
            print("✅ .env file already exists")
            return
        
        if env_example.exists():
            print("📝 Creating .env file from template...")
            env_file.write_text(env_example.read_text())
            print("✅ .env file created")
            print("⚠️  Please edit .env file to configure your AWS credentials")
        else:
            print("⚠️  No .env.example template found")
    
    def create_directories(self) -> None:
        """Create required project directories."""
        directories = [
            "data",
            "data/templates", 
            "data/knowledge_base",
            "data/storage",
            "logs"
        ]
        
        for dir_path in directories:
            full_path = self.project_root / dir_path
            full_path.mkdir(parents=True, exist_ok=True)
            self.log(f"Created directory: {dir_path}")
        
        print("✅ Project directories created")
    
    def run_validation(self) -> bool:
        """Run environment validation."""
        print("\n🔍 Running environment validation...")
        
        validator = EnvironmentValidator()
        results = validator.run_full_validation()
        
        # Print results
        for result in results:
            status_symbol = {
                ValidationStatus.VALID: "✅",
                ValidationStatus.WARNING: "⚠️",
                ValidationStatus.ERROR: "❌"
            }[result.status]
            
            print(f"{status_symbol} {result.message}")
            
            if result.status == ValidationStatus.ERROR and result.fix_suggestion:
                print(f"   Fix: {result.fix_suggestion}")
        
        summary = validator.get_validation_summary()
        print(f"\nValidation Summary: {summary['valid']} valid, {summary['warning']} warnings, {summary['error']} errors")
        
        return not validator.has_critical_errors()
    
    def setup(self) -> bool:
        """Run complete environment setup."""
        print("🚀 Setting up ODCS Agent development environment...")
        print("="*60)
        
        # Check Python version
        if not self.check_python_version():
            return False
        
        # Setup virtual environment
        if not self.setup_virtual_environment():
            return False
        
        # Create directories
        self.create_directories()
        
        # Create .env file
        self.create_env_file()
        
        # Install dependencies
        if not self.install_dependencies():
            return False
        
        # Run validation
        if not self.run_validation():
            print("\n⚠️  Setup completed with warnings. Please review and fix issues above.")
            return False
        
        print("\n🎉 Environment setup completed successfully!")
        print("\nNext steps:")
        print("1. Edit .env file to configure your AWS credentials")
        print("2. Enable Claude Sonnet 4.5 model access in AWS Bedrock console")
        print("3. Run: python -m odcs_agent.environment to validate setup")
        
        return True


def main() -> None:
    """Main entry point for setup script."""
    parser = argparse.ArgumentParser(description="Setup ODCS Agent development environment")
    parser.add_argument("--force", action="store_true", help="Force reinstall packages")
    parser.add_argument("--verbose", "-v", action="store_true", help="Verbose output")
    parser.add_argument("--validate-only", action="store_true", help="Only run validation")
    
    args = parser.parse_args()
    
    if args.validate_only:
        # Just run validation
        sys.path.insert(0, str(Path(__file__).parent.parent / "src"))
        from odcs_agent.environment import validate_environment
        success = validate_environment()
        sys.exit(0 if success else 1)
    
    # Run full setup
    setup = EnvironmentSetup(force=args.force, verbose=args.verbose)
    success = setup.setup()
    
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()