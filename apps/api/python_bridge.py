"""FastAPI bridge to expose Python ODCS agent to Node.js backend."""

import json
import logging
import sys
import yaml
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent / "src"))

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, ValidationError
import uvicorn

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


@app.get("/health")
async def health():
    """Health check."""
    return {"status": "ok"}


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
                
            except Exception as e:
                logger.error(f"Error generating contract: {e}", exc_info=True)
                return ChatResponse(
                    response=f"Error generating contract: {str(e)}",
                    proposal=None
                )
        
        else:
            # Regular conversation (questions, help, etc.) - use normal agent
            logger.info("Processing regular conversation")
            
            result = agent.process_user_input(request.message, context)
            
            return ChatResponse(
                response=result.message,
                proposal=None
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
