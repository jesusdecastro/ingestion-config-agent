"""FastAPI bridge to expose Python ODCS agent to Node.js backend."""

import json
import logging
import sys
import yaml
import subprocess
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent / "src"))

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, ValidationError
import uvicorn
import boto3
from botocore.exceptions import ClientError, NoCredentialsError

from odcs_agent.config import Config
from odcs_agent.models.odcs_models import DataContract
from odcs_agent.agent.factory import create_odcs_agent
from odcs_agent.models.agent_models import ODCSProposal

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="ODCS Agent Bridge")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize config and agent
config = Config.from_env()
agent = None

@app.on_event("startup")
async def startup_event():
    """Initialize agent on startup."""
    global agent
    try:
        logger.info("Initializing ODCS Agent with Bedrock...")
        agent = create_odcs_agent(config=config)
        logger.info("ODCS Agent initialized successfully")
    except Exception as e:
        logger.error(f"Failed to initialize agent: {e}")
        logger.warning("Agent will not be available for chat requests")


class ChatRequest(BaseModel):
    """Chat request."""

    message: str
    context: str | None = None
    sessionId: str | None = None


class ProposalData(BaseModel):
    """Proposal data."""

    newContent: str
    reason: str
    originalContent: str


class ChatResponse(BaseModel):
    """Chat response."""

    response: str
    proposal: ProposalData | None = None


class ValidateRequest(BaseModel):
    """Validation request."""

    content: str
    format: str


class ValidateResponse(BaseModel):
    """Validation response."""

    valid: bool
    errors: list[str] | None = None
    warnings: list[str] | None = None


class AWSStatusResponse(BaseModel):
    """AWS credentials status response."""

    valid: bool
    account: str | None = None
    identity: str | None = None
    error: str | None = None


class ReconnectResponse(BaseModel):
    """AWS reconnection response."""

    success: bool
    message: str
    account: str | None = None
    identity: str | None = None


@app.get("/health")
async def health():
    """Health check."""
    return {"status": "ok"}


def check_aws_credentials() -> tuple[bool, str | None, str | None, str | None]:
    """Check if AWS credentials are valid.
    
    :returns: Tuple of (valid, account, identity, error)
    """
    try:
        sts = boto3.client('sts')
        response = sts.get_caller_identity()
        return (
            True,
            response.get('Account'),
            response.get('Arn'),
            None
        )
    except (ClientError, NoCredentialsError) as e:
        error_msg = str(e)
        if 'ExpiredToken' in error_msg or 'expired' in error_msg.lower():
            return (False, None, None, "AWS credentials have expired")
        elif 'InvalidClientTokenId' in error_msg:
            return (False, None, None, "AWS credentials are invalid")
        else:
            return (False, None, None, f"AWS error: {error_msg}")
    except Exception as e:
        return (False, None, None, f"Unexpected error: {str(e)}")


def reconnect_aws(profile: str = "tribu-aws") -> tuple[bool, str, str | None, str | None]:
    """Reconnect to AWS using SSO login.
    
    :param profile: AWS profile name
    :returns: Tuple of (success, message, account, identity)
    """
    try:
        # Run AWS SSO login
        logger.info(f"Running AWS SSO login for profile: {profile}")
        result = subprocess.run(
            ["aws", "sso", "login", "--profile", profile],
            capture_output=True,
            text=True,
            timeout=60
        )
        
        if result.returncode != 0:
            error_msg = result.stderr or result.stdout
            logger.error(f"AWS SSO login failed: {error_msg}")
            return (False, f"SSO login failed: {error_msg}", None, None)
        
        # Verify credentials after login
        valid, account, identity, error = check_aws_credentials()
        
        if valid:
            logger.info(f"AWS reconnection successful: {account}")
            return (True, "AWS credentials refreshed successfully", account, identity)
        else:
            logger.error(f"Credentials still invalid after login: {error}")
            return (False, f"Login succeeded but credentials invalid: {error}", None, None)
            
    except subprocess.TimeoutExpired:
        return (False, "SSO login timed out (60s)", None, None)
    except FileNotFoundError:
        return (False, "AWS CLI not found. Please install AWS CLI.", None, None)
    except Exception as e:
        logger.error(f"Reconnection error: {e}", exc_info=True)
        return (False, f"Reconnection error: {str(e)}", None, None)


@app.get("/aws/status", response_model=AWSStatusResponse)
async def aws_status():
    """Check AWS credentials status."""
    valid, account, identity, error = check_aws_credentials()
    return AWSStatusResponse(
        valid=valid,
        account=account,
        identity=identity,
        error=error
    )


@app.post("/aws/reconnect", response_model=ReconnectResponse)
async def aws_reconnect():
    """Reconnect to AWS using SSO login."""
    global agent
    
    success, message, account, identity = reconnect_aws()
    
    if success:
        # Reinitialize agent with new credentials
        try:
            logger.info("Reinitializing agent with new credentials...")
            config = Config.from_env()
            agent = create_odcs_agent(config=config)
            logger.info("Agent reinitialized successfully")
        except Exception as e:
            logger.error(f"Failed to reinitialize agent: {e}")
            return ReconnectResponse(
                success=False,
                message=f"Credentials refreshed but agent failed to reinitialize: {str(e)}",
                account=account,
                identity=identity
            )
    
    return ReconnectResponse(
        success=success,
        message=message,
        account=account,
        identity=identity
    )


@app.post("/agent/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """Process chat message with structured output (no tools, no loops)."""
    global agent
    
    if agent is None:
        raise HTTPException(
            status_code=503,
            detail="Agent not initialized. Check AWS credentials and Bedrock access."
        )
    
    try:
        # Prepare context for agent
        context = {}
        if request.context:
            try:
                # Try to parse context as YAML/JSON
                context["datacontract"] = yaml.safe_load(request.context)
                context["format"] = "yaml"
            except:
                context["editor_content"] = request.context
        
        if request.sessionId:
            context["session_id"] = request.sessionId
        
        # Detect if user wants to generate/modify contract
        is_generation_request = any(
            keyword in request.message.lower()
            for keyword in [
                "crea", "genera", "haz", "create", "generate", "make",
                "modifica", "modify", "actualiza", "update", "cambia", "change"
            ]
        )
        
        if is_generation_request:
            # Use structured output for contract generation (NO TOOLS, NO LOOPS)
            logger.info("Generating contract with structured_output")
            
            try:
                proposal_result = agent.generate_contract_structured(
                    request.message,
                    context
                )
                
                # Create proposal from structured output
                proposal = ProposalData(
                    newContent=proposal_result.content,
                    reason=proposal_result.reason,
                    originalContent=request.context or ""
                )
                
                # Generate response message
                if proposal_result.validation_passed:
                    response_msg = (
                        f"✅ I've generated a valid ODCS contract. {proposal_result.reason}\n\n"
                        "Review the proposed changes below and click Accept to apply them."
                    )
                else:
                    response_msg = (
                        f"⚠️ I've generated an ODCS contract but it has validation issues. "
                        f"{proposal_result.reason}\n\n"
                        "Review and fix the issues before accepting."
                    )
                
                logger.info(f"✅ Proposal created successfully: {len(proposal.newContent)} chars")
                
                return ChatResponse(
                    response=response_msg,
                    proposal=proposal
                )
                
            except ClientError as e:
                error_code = e.response.get('Error', {}).get('Code', '')
                error_msg = str(e)
                
                if 'ExpiredToken' in error_code or 'expired' in error_msg.lower():
                    raise HTTPException(
                        status_code=401,
                        detail="AWS_CREDENTIALS_EXPIRED"
                    )
                elif 'UnrecognizedClientException' in error_code:
                    raise HTTPException(
                        status_code=401,
                        detail="AWS_CREDENTIALS_INVALID"
                    )
                else:
                    logger.error(f"AWS error generating contract: {e}", exc_info=True)
                    raise HTTPException(
                        status_code=500,
                        detail=f"AWS error: {error_msg}"
                    )
            except Exception as e:
                logger.error(f"Error generating contract: {e}", exc_info=True)
                return ChatResponse(
                    response=f"Error generating contract: {str(e)}",
                    proposal=None
                )
        
        else:
            # Regular conversation (questions, help, etc.) - use normal agent
            logger.info("Processing regular conversation")
            
            try:
                result = agent.process_user_input(request.message, context)
                
                return ChatResponse(
                    response=result.message,
                    proposal=None
                )
            except ClientError as e:
                error_code = e.response.get('Error', {}).get('Code', '')
                error_msg = str(e)
                
                if 'ExpiredToken' in error_code or 'expired' in error_msg.lower():
                    raise HTTPException(
                        status_code=401,
                        detail="AWS_CREDENTIALS_EXPIRED"
                    )
                elif 'UnrecognizedClientException' in error_code:
                    raise HTTPException(
                        status_code=401,
                        detail="AWS_CREDENTIALS_INVALID"
                    )
                else:
                    raise HTTPException(
                        status_code=500,
                        detail=f"AWS error: {error_msg}"
                    )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Chat processing error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e)) from e


@app.post("/agent/validate", response_model=ValidateResponse)
async def validate(request: ValidateRequest):
    """Validate contract content using ODCS Pydantic models."""
    try:
        errors = []
        warnings = []

        # Parse content based on format
        if request.format == "json":
            try:
                data = json.loads(request.content)
            except json.JSONDecodeError as e:
                errors.append(f"Invalid JSON: {e}")
                return ValidateResponse(valid=False, errors=errors)
        elif request.format == "yaml":
            try:
                data = yaml.safe_load(request.content)
            except yaml.YAMLError as e:
                errors.append(f"Invalid YAML: {e}")
                return ValidateResponse(valid=False, errors=errors)
        else:
            errors.append(f"Unsupported format: {request.format}")
            return ValidateResponse(valid=False, errors=errors)

        # Validate against ODCS DataContract model
        try:
            DataContract(**data)
        except ValidationError as e:
            for error in e.errors():
                field = ".".join(str(x) for x in error["loc"])
                errors.append(f"{field}: {error['msg']}")

        return ValidateResponse(
            valid=len(errors) == 0,
            errors=errors if errors else None,
            warnings=warnings if warnings else None,
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e)) from e


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000, log_level="info")
