"""
Agent factory for creating and configuring ODCS Agent instances.

This module provides factory functions to create properly configured
ODCS Agent instances with all necessary dependencies.
"""

import logging
import os
from typing import Optional, Any

from ..config import Config, get_config
from ..models.validators import DataContractValidator
from .odcs_agent import ODCSAgent
from .tools import ODCSTools


logger = logging.getLogger(__name__)


class AgentFactory:
    """
    Factory for creating ODCS Agent instances.
    
    Handles dependency injection and configuration management
    for creating fully functional ODCS Agent instances.
    """

    @staticmethod
    def create_agent(
        config: Optional[Config] = None,
        validator: Optional[DataContractValidator] = None,
        rag_system: Optional[Any] = None,
        template_system: Optional[Any] = None,
    ) -> ODCSAgent:
        """
        Create a fully configured ODCS Agent instance.

        Args:
            config: Configuration object (uses global config if None)
            validator: Pydantic validator instance (creates default if None)
            rag_system: RAG system instance (optional)
            template_system: Template system instance (optional)

        Returns:
            Configured ODCSAgent instance

        Raises:
            Exception: If agent creation fails
        """
        try:
            # Use provided config or get global config
            if config is None:
                config = get_config()

            # Create default validator if not provided
            if validator is None:
                validator = AgentFactory._create_default_validator()

            # Create tools with dependencies
            tools = ODCSTools(
                validator=validator,
                rag_system=rag_system,
                template_system=template_system,
            )

            # Create agent instance
            agent = ODCSAgent(
                validator=validator,
                rag_system=rag_system,
                template_system=template_system,
            )

            logger.info("ODCS Agent created successfully")
            return agent

        except Exception as e:
            logger.error(f"Failed to create ODCS Agent: {e}")
            raise

    @staticmethod
    def create_agent_with_fallbacks(
        config: Optional[Config] = None,
        enable_rag: bool = True,
        enable_templates: bool = True,
    ) -> ODCSAgent:
        """
        Create ODCS Agent with AWS Bedrock - no fallbacks, proper error handling.

        This method creates a fully functional agent with Bedrock integration.
        If Bedrock is not available, it raises an error rather than falling back.

        Args:
            config: Configuration object (uses global config if None)
            enable_rag: Whether to attempt RAG system initialization
            enable_templates: Whether to attempt template system initialization

        Returns:
            ODCSAgent instance with Bedrock integration

        Raises:
            Exception: If Bedrock agent creation fails
        """
        try:
            # Use provided config or get global config
            if config is None:
                config = get_config()

            logger.info(f"Creating ODCS Agent with Bedrock model: {config.llm.model_id}")
            logger.info(f"AWS Region: {config.llm.region}")

            # Verify AWS credentials and Bedrock access
            AgentFactory._verify_bedrock_access(config)

            # Create validator (required)
            validator = AgentFactory._create_default_validator()

            # Attempt to create RAG system
            rag_system = None
            if enable_rag:
                try:
                    rag_system = AgentFactory._create_rag_system(config)
                    logger.info("RAG system initialized successfully")
                except Exception as e:
                    logger.warning(f"RAG system initialization failed: {e}")
                    # RAG failure is not critical, continue without it

            # Attempt to create template system
            template_system = None
            if enable_templates:
                try:
                    template_system = AgentFactory._create_template_system(config)
                    logger.info("Template system initialized successfully")
                except Exception as e:
                    logger.warning(f"Template system initialization failed: {e}")
                    # Template failure is not critical, continue without it

            # Create agent with Bedrock integration
            agent = ODCSAgent(
                validator=validator,
                rag_system=rag_system,
                template_system=template_system,
            )

            logger.info("ODCS Agent created successfully with Bedrock integration")
            return agent

        except Exception as e:
            logger.error(f"Failed to create ODCS Agent with Bedrock: {e}")
            raise

    @staticmethod
    def _verify_bedrock_access(config: Config) -> None:
        """
        Verify AWS Bedrock access with proper role assumption.
        
        Uses GR_Data SSO profile and assumes tribu-aws role.
        Automatically attempts SSO login if credentials are missing or expired.
        
        Args:
            config: Configuration object
            
        Raises:
            Exception: If Bedrock access verification fails after retry
        """
        import subprocess
        
        max_retries = 1
        for attempt in range(max_retries + 1):
            try:
                import boto3
                from botocore.exceptions import (
                    ClientError, NoCredentialsError, TokenRetrievalError
                )
                
                # Always use tribu-aws profile (ignore AWS_PROFILE env var)
                aws_profile = 'tribu-aws'
                logger.info("Using AWS profile: %s", aws_profile)
                
                # Create session with profile
                session = boto3.Session(profile_name=aws_profile)
                
                # Test STS access to verify credentials
                sts = session.client('sts', region_name=config.llm.region)
                try:
                    identity = sts.get_caller_identity()
                    logger.info(
                        "AWS Identity verified: %s",
                        identity.get('Arn', 'Unknown')
                    )
                    logger.info("Account: %s", identity.get('Account', 'Unknown'))
                except ClientError as e:
                    error_code = e.response['Error']['Code']
                    if error_code in ['InvalidClientTokenId', 'ExpiredToken']:
                        if attempt < max_retries:
                            logger.warning(
                                "AWS SSO session expired. "
                                "Attempting automatic login..."
                            )
                            raise  # Will be caught and trigger SSO login
                        raise Exception(
                            "AWS SSO session expired. Please run:\n"
                            "  aws sso login --profile GR_Data\n"
                            "Then try again."
                        )
                    raise
                
                # Test Bedrock access
                bedrock = session.client('bedrock', region_name=config.llm.region)
                
                # Verify basic Bedrock access by listing models
                try:
                    models = bedrock.list_foundation_models(
                        byProvider='anthropic'
                    )
                    model_count = len(models.get('modelSummaries', []))
                    logger.info(
                        "Bedrock access verified - found %d Anthropic models",
                        model_count
                    )
                except ClientError as e:
                    if e.response['Error']['Code'] == 'AccessDeniedException':
                        raise Exception(
                            "AWS credentials don't have permission to access "
                            "Bedrock. Verify the tribu-aws role has Bedrock "
                            "permissions."
                        )
                    raise
                
                # Test inference profile access
                bedrock_runtime = session.client(
                    'bedrock-runtime',
                    region_name=config.llm.region
                )
                inference_profile_id = config.llm.model_id
                logger.info(
                    "Bedrock runtime client created for: %s",
                    inference_profile_id
                )
                logger.info(
                    "Bedrock access verified in region: %s",
                    config.llm.region
                )
                
                # Success - exit retry loop
                return
                
            except (NoCredentialsError, TokenRetrievalError, ClientError) as e:
                if attempt < max_retries:
                    # Attempt automatic SSO login
                    logger.warning(
                        "AWS credentials not found or expired. "
                        "Attempting automatic SSO login..."
                    )
                    try:
                        result = subprocess.run(
                            ['aws', 'sso', 'login', '--profile', 'GR_Data'],
                            capture_output=True,
                            text=True,
                            timeout=120  # 2 minute timeout
                        )
                        
                        if result.returncode == 0:
                            logger.info("AWS SSO login successful. Retrying...")
                            continue  # Retry verification
                        else:
                            logger.error(
                                "AWS SSO login failed: %s",
                                result.stderr
                            )
                            raise Exception(
                                "Automatic AWS SSO login failed. "
                                "Please run manually:\n"
                                "  aws sso login --profile GR_Data"
                            )
                    except subprocess.TimeoutExpired:
                        raise Exception(
                            "AWS SSO login timed out. "
                            "Please run manually:\n"
                            "  aws sso login --profile GR_Data"
                        )
                    except FileNotFoundError:
                        raise Exception(
                            "AWS CLI not found. Please install AWS CLI and run:\n"
                            "  aws sso login --profile GR_Data"
                        )
                else:
                    # Final attempt failed
                    raise Exception(
                        "AWS credentials not found after SSO login attempt. "
                        "Please run:\n"
                        "  aws sso login --profile GR_Data"
                    )
            except Exception as e:
                # Re-raise with context if not already formatted
                if "aws sso login" not in str(e):
                    raise Exception(
                        f"Bedrock access verification failed: {e}"
                    )
                raise

    @staticmethod
    def _create_default_validator() -> DataContractValidator:
        """Create a default DataContractValidator instance."""
        try:
            # Create a minimal validator instance for basic functionality
            return DataContractValidator()
            
        except Exception as e:
            logger.error(f"Failed to create default validator: {e}")
            raise

    @staticmethod
    def _create_rag_system(
        config: Config,
        boto_session: Optional[Any] = None
    ) -> Optional[Any]:
        """Create RAG system instance.

        :param config: Configuration object
        :param boto_session: Boto3 session for AWS Bedrock
        :returns: RAG system instance or None if creation fails
        """
        try:
            from ..rag.rag_system import RAGSystem
            from pathlib import Path

            # Create RAG system with Bedrock embeddings
            kb_path = Path(config.knowledge_base_dir)
            rag_system = RAGSystem(
                storage_path=kb_path,
                use_faiss=True,
                use_bedrock_embeddings=True,
                boto_session=boto_session,
                aws_region=config.aws_region,
                model_name="amazon.titan-embed-text-v2:0"
            )

            logger.info("RAG system created successfully with Bedrock embeddings")
            return rag_system

        except Exception as e:
            logger.error(f"RAG system creation failed: {e}")
            return None

    @staticmethod
    def _create_template_system(config: Config) -> Optional[Any]:
        """Create template system instance.

        :param config: Configuration object
        :returns: Template system instance or None if creation fails
        """
        try:
            from ..templates.manager import TemplateManager
            from ..templates.analyzer import PydanticModelAnalyzer
            from ..templates.generator import TemplateGenerator
            from ..templates.documentation_generator import DocumentationGenerator
            from ..templates.odcs_documentation_generator import (
                ODCSDocumentationGenerator
            )
            from ..templates.model_example_generator import ModelExampleFactory
            from ..storage.template_storage import LocalTemplateStorage
            from ..storage.local import LocalFileStorage
            from pathlib import Path

            # Create base file storage
            templates_path = Path(config.templates_dir)
            file_storage = LocalFileStorage(str(templates_path.parent))

            # Create storage for templates
            storage = LocalTemplateStorage(
                file_storage=file_storage, templates_dir=templates_path.name
            )

            # Create template manager (only needs storage)
            template_manager = TemplateManager(storage=storage)

            # Create additional components separately
            analyzer = PydanticModelAnalyzer()
            template_generator = TemplateGenerator(analyzer)
            doc_generator = DocumentationGenerator(analyzer)
            odcs_doc_generator = ODCSDocumentationGenerator()
            example_factory = ModelExampleFactory()

            # Create template system with all components
            template_system = {
                "manager": template_manager,
                "analyzer": analyzer,
                "template_generator": template_generator,
                "doc_generator": doc_generator,
                "odcs_doc_generator": odcs_doc_generator,
                "example_factory": example_factory,
                "storage": storage,
            }

            logger.info("Template system created successfully with all components")
            return template_system

        except Exception as e:
            logger.error(f"Template system creation failed: {e}")
            return None


def create_odcs_agent(
    config: Optional[Config] = None,
    **kwargs
) -> ODCSAgent:
    """
    Convenience function to create an ODCS Agent instance.

    Args:
        config: Configuration object (optional)
        **kwargs: Additional arguments passed to AgentFactory.create_agent_with_fallbacks

    Returns:
        Configured ODCSAgent instance
    """
    return AgentFactory.create_agent_with_fallbacks(config=config, **kwargs)


def create_minimal_agent() -> ODCSAgent:
    """
    Create a minimal ODCS Agent for testing or basic functionality.

    Returns:
        ODCSAgent with minimal configuration
    """
    return AgentFactory.create_agent_with_fallbacks(
        enable_rag=False,
        enable_templates=False,
    )