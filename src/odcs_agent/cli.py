"""Command-line interface for ODCS Agent development and testing."""

import sys
import argparse
import logging
from pathlib import Path
from typing import Optional

from odcs_agent.config import get_config
from odcs_agent.environment import validate_environment


def setup_logging(debug: bool = False) -> None:
    """Setup logging configuration."""
    level = logging.DEBUG if debug else logging.INFO
    
    logging.basicConfig(
        level=level,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.StreamHandler(sys.stdout),
            logging.FileHandler('logs/odcs_agent.log', mode='a')
        ]
    )


def cmd_validate(args: argparse.Namespace) -> int:
    """Validate environment command."""
    print("🔍 Validating ODCS Agent environment...")
    
    success = validate_environment()
    return 0 if success else 1


def cmd_config(args: argparse.Namespace) -> int:
    """Show configuration command."""
    config = get_config()
    
    print("📋 ODCS Agent Configuration")
    print("=" * 40)
    print(f"Environment: {config.environment}")
    print(f"Debug Mode: {config.debug}")
    print(f"LLM Provider: {config.llm.provider}")
    print(f"Model ID: {config.llm.model_id}")
    print(f"AWS Region: {config.llm.region}")
    print(f"Agent Name: {config.llm.agent_name}")
    print(f"Temperature: {config.llm.temperature}")
    print(f"Max Tokens: {config.llm.max_tokens}")
    
    if args.verbose:
        print("\n📁 Paths:")
        print(f"Project Root: {config.project_root}")
        print(f"Data Directory: {config.data_dir}")
        print(f"Templates Directory: {config.templates_dir}")
        print(f"Knowledge Base: {config.knowledge_base_dir}")
        
        print("\n🔧 RAG Configuration:")
        print(f"Vector Store: {config.rag.vector_store_type}")
        print(f"Embedding Model: {config.rag.embedding_model}")
        print(f"Chunk Size: {config.rag.chunk_size}")
        print(f"Search K: {config.rag.search_k}")
    
    return 0


def cmd_test_bedrock(args: argparse.Namespace) -> int:
    """Test Bedrock connectivity command."""
    print("🔗 Testing AWS Bedrock connectivity...")
    
    try:
        import boto3
        from botocore.exceptions import ClientError, NoCredentialsError
        
        config = get_config()
        
        # Create Bedrock client
        session = boto3.Session()
        bedrock_client = session.client('bedrock-runtime', region_name=config.llm.region)
        
        # Test with a simple model invocation (this will fail if model access is not enabled)
        test_prompt = "Hello, this is a test."
        
        try:
            response = bedrock_client.invoke_model(
                modelId=config.llm.model_id,
                body='{"anthropic_version": "bedrock-2023-05-31", "max_tokens": 10, "messages": [{"role": "user", "content": "Hi"}]}',
                contentType='application/json'
            )
            
            print("✅ Bedrock connectivity test successful")
            print(f"✅ Model {config.llm.model_id} is accessible")
            return 0
            
        except ClientError as e:
            error_code = e.response['Error']['Code']
            
            if error_code == 'ValidationException':
                print("⚠️  Bedrock client works but model access may not be enabled")
                print(f"Model ID: {config.llm.model_id}")
                print("Please enable model access in AWS Bedrock console")
            elif error_code == 'AccessDeniedException':
                print("❌ Access denied to Bedrock service")
                print("Check your AWS credentials and IAM permissions")
            else:
                print(f"❌ Bedrock error: {error_code} - {e.response['Error']['Message']}")
            
            return 1
            
    except NoCredentialsError:
        print("❌ No AWS credentials found")
        print("Configure credentials using 'aws configure' or environment variables")
        return 1
        
    except ImportError:
        print("❌ boto3 not installed")
        print("Install with: pip install boto3")
        return 1
    
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return 1


def cmd_interactive(args: argparse.Namespace) -> int:
    """Start interactive agent session command."""
    print("🤖 Starting ODCS Agent interactive session...")
    print("(This will be implemented in task 4)")
    
    # TODO: Implement interactive session in task 4
    print("⚠️  Interactive session not yet implemented")
    print("This will be available after Strands Agent implementation is complete")
    
    return 0


def cmd_generate_sample(args: argparse.Namespace) -> int:
    """Generate sample DataContract command."""
    print("📝 Generating sample DataContract...")
    print("(This will be implemented in task 4)")
    
    # TODO: Implement sample generation in task 4
    print("⚠️  Sample generation not yet implemented")
    print("This will be available after ODCS tools implementation is complete")
    
    return 0


def main() -> None:
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description="ODCS Agent CLI for development and testing",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  odcs-agent validate              # Validate environment
  odcs-agent config --verbose     # Show detailed configuration
  odcs-agent test-bedrock          # Test AWS Bedrock connectivity
  odcs-agent interactive           # Start interactive session
  odcs-agent generate-sample       # Generate sample DataContract
        """
    )
    
    parser.add_argument(
        "--debug", 
        action="store_true", 
        help="Enable debug logging"
    )
    
    subparsers = parser.add_subparsers(dest="command", help="Available commands")
    
    # Validate command
    validate_parser = subparsers.add_parser("validate", help="Validate environment setup")
    
    # Config command
    config_parser = subparsers.add_parser("config", help="Show configuration")
    config_parser.add_argument("--verbose", "-v", action="store_true", help="Show detailed config")
    
    # Test Bedrock command
    bedrock_parser = subparsers.add_parser("test-bedrock", help="Test AWS Bedrock connectivity")
    
    # Interactive command
    interactive_parser = subparsers.add_parser("interactive", help="Start interactive agent session")
    
    # Generate sample command
    sample_parser = subparsers.add_parser("generate-sample", help="Generate sample DataContract")
    
    args = parser.parse_args()
    
    # Setup logging
    setup_logging(args.debug)
    
    # Ensure logs directory exists
    Path("logs").mkdir(exist_ok=True)
    
    # Route to appropriate command
    if args.command == "validate":
        return cmd_validate(args)
    elif args.command == "config":
        return cmd_config(args)
    elif args.command == "test-bedrock":
        return cmd_test_bedrock(args)
    elif args.command == "interactive":
        return cmd_interactive(args)
    elif args.command == "generate-sample":
        return cmd_generate_sample(args)
    else:
        parser.print_help()
        return 1


if __name__ == "__main__":
    sys.exit(main())