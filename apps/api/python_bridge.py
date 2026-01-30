"""FastAPI bridge to expose Python ODCS agent to Node.js backend."""

import json
import logging
import sys
import yaml
import subprocess
import os
from pathlib import Path
from datetime import datetime
from typing import Optional

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent / "backend"))

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, ValidationError
import uvicorn
import boto3
from botocore.exceptions import ClientError, NoCredentialsError

from backend.config import AppConfig

# Load configuration
config = AppConfig()

from models.odcs_models import DataContract
from agent.factory import create_odcs_agent
from models.agent_models import ODCSProposal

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

# Load configuration
config = AppConfig()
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
    
    Opens browser for AWS SSO authentication.
    
    :param profile: AWS profile name
    :returns: Tuple of (success, message, account, identity)
    """
    try:
        # Run AWS SSO login - must allow browser interaction
        logger.info(f"Running AWS SSO login for profile: {profile}")
        
        # Clear any cached credentials first
        try:
            # Force logout to clear cached tokens
            if os.name == 'nt':  # Windows
                subprocess.run(
                    f"aws sso logout --profile {profile}",
                    shell=True,
                    timeout=10,
                    capture_output=True,
                    creationflags=subprocess.CREATE_NEW_CONSOLE if hasattr(subprocess, 'CREATE_NEW_CONSOLE') else 0
                )
            else:
                subprocess.run(
                    ["aws", "sso", "logout", "--profile", profile],
                    timeout=10,
                    capture_output=True
                )
            logger.info("Cleared cached AWS credentials")
        except Exception as e:
            logger.warning(f"Failed to logout (may not be logged in): {e}")
        
        # Now run login - this will open browser
        if os.name == 'nt':  # Windows
            # Use shell=True and don't capture output to allow browser interaction
            # CREATE_NEW_CONSOLE allows the browser to open properly
            result = subprocess.run(
                f"aws sso login --profile {profile}",
                shell=True,
                timeout=180,  # 3 minutes for user to complete authentication
                creationflags=subprocess.CREATE_NEW_CONSOLE if hasattr(subprocess, 'CREATE_NEW_CONSOLE') else 0
            )
        else:  # Unix/Linux/Mac
            result = subprocess.run(
                ["aws", "sso", "login", "--profile", profile],
                timeout=180
            )
        
        if result.returncode != 0:
            logger.error(f"AWS SSO login failed with code: {result.returncode}")
            return (False, "SSO login failed. Please check your AWS configuration.", None, None)
        
        # Give AWS time to update credentials file
        import time
        logger.info("Login completed, waiting for credentials to update...")
        time.sleep(3)
        
        # Verify credentials after login
        valid, account, identity, error = check_aws_credentials()
        
        if valid:
            logger.info(f"AWS reconnection successful: {account}")
            # Clear boto3 credential cache to force reload
            import boto3
            boto3.DEFAULT_SESSION = None
            return (True, "AWS credentials refreshed successfully", account, identity)
        else:
            logger.error(f"Credentials still invalid after login: {error}")
            return (False, f"Login completed but credentials still invalid: {error}", None, None)
            
    except subprocess.TimeoutExpired:
        logger.warning("SSO login timed out - user may not have completed authentication")
        return (False, "SSO login timed out. Please complete authentication in browser within 3 minutes.", None, None)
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
            config = AppConfig()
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


# ============================================================================
# Project Management Models
# ============================================================================

class ProjectCreate(BaseModel):
    """Create project request."""
    name: str
    description: str
    path: str
    tags: list[str]


class ProjectUpdate(BaseModel):
    """Update project request."""
    name: Optional[str] = None
    description: Optional[str] = None
    tags: Optional[list[str]] = None


class ProjectResponse(BaseModel):
    """Project response."""
    id: str
    name: str
    description: str
    path: str
    lastModified: str
    contractCount: int
    tags: list[str]


class ContractSave(BaseModel):
    """Save contract request."""
    projectId: str
    contractName: str
    content: str
    format: str
    metadata: dict


class ContractLoad(BaseModel):
    """Load contract response."""
    content: str
    format: str
    metadata: dict
    lastModified: str


# ============================================================================
# Project Management Endpoints
# ============================================================================

@app.post("/projects/create", response_model=ProjectResponse)
async def create_project(project: ProjectCreate):
    """Create a new project directory structure."""
    try:
        project_path = Path(project.path)
        
        # Create project directory
        project_path.mkdir(parents=True, exist_ok=True)
        
        # Create subdirectories
        (project_path / "contracts").mkdir(exist_ok=True)
        (project_path / "exports").mkdir(exist_ok=True)
        
        # Create project metadata file
        project_id = project_path.name
        metadata = {
            "id": project_id,
            "name": project.name,
            "description": project.description,
            "path": str(project_path),
            "tags": project.tags,
            "created": datetime.now().isoformat(),
            "lastModified": datetime.now().isoformat(),
        }
        
        metadata_file = project_path / "project.json"
        with open(metadata_file, "w") as f:
            json.dump(metadata, f, indent=2)
        
        # Count contracts
        contract_count = len(list((project_path / "contracts").glob("*.yaml"))) + \
                        len(list((project_path / "contracts").glob("*.json")))
        
        logger.info(f"Created project: {project.name} at {project_path}")
        
        return ProjectResponse(
            id=project_id,
            name=project.name,
            description=project.description,
            path=str(project_path),
            lastModified=metadata["lastModified"],
            contractCount=contract_count,
            tags=project.tags,
        )
        
    except Exception as e:
        logger.error(f"Failed to create project: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e)) from e


@app.get("/projects/list")
async def list_projects(base_path: str):
    """List all projects in the base path."""
    try:
        base = Path(base_path)
        if not base.exists():
            return []
        
        projects = []
        
        # Find all project.json files
        for project_file in base.rglob("project.json"):
            try:
                with open(project_file) as f:
                    metadata = json.load(f)
                
                project_path = project_file.parent
                
                # Count contracts
                contract_count = len(list((project_path / "contracts").glob("*.yaml"))) + \
                                len(list((project_path / "contracts").glob("*.json")))
                
                projects.append(ProjectResponse(
                    id=metadata.get("id", project_path.name),
                    name=metadata.get("name", project_path.name),
                    description=metadata.get("description", ""),
                    path=str(project_path),
                    lastModified=metadata.get("lastModified", datetime.now().isoformat()),
                    contractCount=contract_count,
                    tags=metadata.get("tags", []),
                ))
            except Exception as e:
                logger.warning(f"Failed to load project {project_file}: {e}")
                continue
        
        return projects
        
    except Exception as e:
        logger.error(f"Failed to list projects: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e)) from e


@app.put("/projects/{project_id}/update")
async def update_project(project_id: str, updates: ProjectUpdate, base_path: str):
    """Update project metadata."""
    try:
        # Find project
        base = Path(base_path)
        project_path = None
        
        for project_file in base.rglob("project.json"):
            with open(project_file) as f:
                metadata = json.load(f)
            if metadata.get("id") == project_id:
                project_path = project_file.parent
                break
        
        if not project_path:
            raise HTTPException(status_code=404, detail="Project not found")
        
        # Load current metadata
        metadata_file = project_path / "project.json"
        with open(metadata_file) as f:
            metadata = json.load(f)
        
        # Update fields
        if updates.name:
            metadata["name"] = updates.name
        if updates.description is not None:
            metadata["description"] = updates.description
        if updates.tags is not None:
            metadata["tags"] = updates.tags
        
        metadata["lastModified"] = datetime.now().isoformat()
        
        # Save metadata
        with open(metadata_file, "w") as f:
            json.dump(metadata, f, indent=2)
        
        # Count contracts
        contract_count = len(list((project_path / "contracts").glob("*.yaml"))) + \
                        len(list((project_path / "contracts").glob("*.json")))
        
        return ProjectResponse(
            id=metadata["id"],
            name=metadata["name"],
            description=metadata["description"],
            path=str(project_path),
            lastModified=metadata["lastModified"],
            contractCount=contract_count,
            tags=metadata["tags"],
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to update project: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e)) from e


@app.delete("/projects/{project_id}/delete")
async def delete_project(project_id: str, base_path: str):
    """Delete a project and all its contents."""
    try:
        # Find project
        base = Path(base_path)
        project_path = None
        
        for project_file in base.rglob("project.json"):
            with open(project_file) as f:
                metadata = json.load(f)
            if metadata.get("id") == project_id:
                project_path = project_file.parent
                break
        
        if not project_path:
            raise HTTPException(status_code=404, detail="Project not found")
        
        # Delete project directory
        import shutil
        shutil.rmtree(project_path)
        
        logger.info(f"Deleted project: {project_id}")
        
        return {"success": True, "message": "Project deleted successfully"}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to delete project: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e)) from e


@app.post("/projects/{project_id}/contracts/save")
async def save_contract(project_id: str, contract: ContractSave, base_path: str):
    """Save a contract to a project."""
    try:
        # Find project
        base = Path(base_path)
        project_path = None
        
        for project_file in base.rglob("project.json"):
            with open(project_file) as f:
                metadata = json.load(f)
            if metadata.get("id") == project_id:
                project_path = project_file.parent
                break
        
        if not project_path:
            raise HTTPException(status_code=404, detail="Project not found")
        
        # Save contract
        contracts_dir = project_path / "contracts"
        contracts_dir.mkdir(exist_ok=True)
        
        extension = "yaml" if contract.format == "yaml" else "json"
        contract_file = contracts_dir / f"{contract.contractName}.{extension}"
        
        with open(contract_file, "w") as f:
            f.write(contract.content)
        
        # Save metadata
        metadata_file = contracts_dir / f"{contract.contractName}.meta.json"
        contract_metadata = {
            **contract.metadata,
            "lastModified": datetime.now().isoformat(),
        }
        with open(metadata_file, "w") as f:
            json.dump(contract_metadata, f, indent=2)
        
        # Update project lastModified
        project_metadata_file = project_path / "project.json"
        with open(project_metadata_file) as f:
            project_metadata = json.load(f)
        project_metadata["lastModified"] = datetime.now().isoformat()
        with open(project_metadata_file, "w") as f:
            json.dump(project_metadata, f, indent=2)
        
        logger.info(f"Saved contract: {contract.contractName} to project {project_id}")
        
        return {"success": True, "message": "Contract saved successfully"}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to save contract: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e)) from e


@app.get("/projects/{project_id}/contracts/{contract_name}/load")
async def load_contract(project_id: str, contract_name: str, base_path: str):
    """Load a contract from a project."""
    try:
        # Find project
        base = Path(base_path)
        project_path = None
        
        for project_file in base.rglob("project.json"):
            with open(project_file) as f:
                metadata = json.load(f)
            if metadata.get("id") == project_id:
                project_path = project_file.parent
                break
        
        if not project_path:
            raise HTTPException(status_code=404, detail="Project not found")
        
        # Find contract file
        contracts_dir = project_path / "contracts"
        contract_file = None
        contract_format = None
        
        for ext in ["yaml", "json"]:
            candidate = contracts_dir / f"{contract_name}.{ext}"
            if candidate.exists():
                contract_file = candidate
                contract_format = ext
                break
        
        if not contract_file:
            raise HTTPException(status_code=404, detail="Contract not found")
        
        # Load contract
        with open(contract_file) as f:
            content = f.read()
        
        # Load metadata
        metadata_file = contracts_dir / f"{contract_name}.meta.json"
        if metadata_file.exists():
            with open(metadata_file) as f:
                contract_metadata = json.load(f)
        else:
            contract_metadata = {}
        
        # Get file modification time
        last_modified = datetime.fromtimestamp(contract_file.stat().st_mtime).isoformat()
        
        return ContractLoad(
            content=content,
            format=contract_format,
            metadata=contract_metadata,
            lastModified=last_modified,
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to load contract: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e)) from e


@app.get("/projects/{project_id}/contracts/list")
async def list_contracts(project_id: str, base_path: str):
    """List all contracts in a project."""
    try:
        # Find project
        base = Path(base_path)
        project_path = None
        
        for project_file in base.rglob("project.json"):
            with open(project_file) as f:
                metadata = json.load(f)
            if metadata.get("id") == project_id:
                project_path = project_file.parent
                break
        
        if not project_path:
            raise HTTPException(status_code=404, detail="Project not found")
        
        # List contracts
        contracts_dir = project_path / "contracts"
        if not contracts_dir.exists():
            return []
        
        contracts = []
        
        for contract_file in contracts_dir.glob("*.yaml"):
            if contract_file.stem.endswith(".meta"):
                continue
            
            # Load metadata
            metadata_file = contracts_dir / f"{contract_file.stem}.meta.json"
            if metadata_file.exists():
                with open(metadata_file) as f:
                    contract_metadata = json.load(f)
            else:
                contract_metadata = {}
            
            last_modified = datetime.fromtimestamp(contract_file.stat().st_mtime).isoformat()
            
            contracts.append({
                "name": contract_file.stem,
                "format": "yaml",
                "lastModified": last_modified,
                "metadata": contract_metadata,
            })
        
        for contract_file in contracts_dir.glob("*.json"):
            if contract_file.stem.endswith(".meta"):
                continue
            
            # Load metadata
            metadata_file = contracts_dir / f"{contract_file.stem}.meta.json"
            if metadata_file.exists():
                with open(metadata_file) as f:
                    contract_metadata = json.load(f)
            else:
                contract_metadata = {}
            
            last_modified = datetime.fromtimestamp(contract_file.stat().st_mtime).isoformat()
            
            contracts.append({
                "name": contract_file.stem,
                "format": "json",
                "lastModified": last_modified,
                "metadata": contract_metadata,
            })
        
        return contracts
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to list contracts: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e)) from e
