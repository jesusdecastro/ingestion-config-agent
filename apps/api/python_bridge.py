"""FastAPI bridge to expose Python ODCS agent to Node.js backend."""

import json
import logging
import sys
from datetime import datetime
from pathlib import Path

import boto3
import uvicorn
import yaml
from botocore.exceptions import ClientError, NoCredentialsError
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, ValidationError

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from backend.agent.factory import create_odcs_agent
from backend.config import AppConfig
from backend.models.odcs_models import DataContract
from backend.rag.knowledge_base import KnowledgeBase
from backend.rag.models import (
    ContentFormat,
    DocumentMetadata,
    DocumentType,
    KnowledgeDocument,
)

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
knowledge_base = None

@app.on_event("startup")
async def startup_event():
    """Initialize agent and knowledge base on startup."""
    global agent, knowledge_base
    try:
        logger.info("Initializing ODCS Agent with Bedrock...")
        agent = create_odcs_agent(config=config)
        logger.info("ODCS Agent initialized successfully")
    except Exception as e:
        logger.error("Failed to initialize agent with Bedrock: %s", e)
        logger.warning("Falling back to mock agent for development")
        try:
            from backend.agent.mock_agent import MockODCSAgent
            agent = MockODCSAgent(config=config)
            logger.info("Mock agent initialized for development")
        except Exception as mock_error:
            logger.error("Failed to initialize mock agent: %s", mock_error)
            agent = None

    try:
        # Initialize knowledge base
        kb_path = Path(config.knowledge_base_dir)
        knowledge_base = KnowledgeBase(storage_path=kb_path)
        logger.info("Knowledge Base initialized at: %s", kb_path)
    except Exception as e:
        logger.error("Failed to initialize knowledge base: %s", e)
        logger.warning("Knowledge base will not be available")
        knowledge_base = None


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
    source_documents: list[dict] | None = None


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
    account_id: str | None = None
    user_arn: str | None = None
    region: str | None = None
    error: str | None = None


class KnowledgeDocumentRequest(BaseModel):
    """Knowledge document creation request."""

    title: str
    content: str
    document_type: str = "documentation"
    category: str = "general"
    tags: list[str] = []
    format: str = "markdown"


class KnowledgeDocumentResponse(BaseModel):
    """Knowledge document response."""

    id: str
    title: str
    document_type: str
    category: str
    tags: list[str]
    created_at: str
    ingested: bool
    file_path: str | None = None


class IngestionStatusResponse(BaseModel):
    """Ingestion status response."""

    total_documents: int
    ingested_count: int
    not_ingested_count: int
    documents: list[dict]


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "agent_initialized": agent is not None,
        "knowledge_base_initialized": knowledge_base is not None,
        "timestamp": datetime.now().isoformat(),
    }


@app.post("/agent/chat", response_model=ChatResponse)
async def chat_endpoint(request: ChatRequest):
    """Chat with ODCS agent."""
    if not agent:
        # Return a helpful message when agent is not available
        return ChatResponse(
            response=(
                "⚠️ The ODCS Agent is not currently available. "
                "This is typically due to AWS Bedrock credentials not being configured. "
                "\n\nYou can still:\n"
                "• Browse and use templates from the Templates section\n"
                "• Upload and manage documents in the Knowledge Base\n"
                "• Edit DataContracts manually in the Editor\n\n"
                "To enable the agent, please configure AWS credentials and restart the server."
            ),
            proposal=None,
            source_documents=None
        )

    try:
        # Build context
        context = {
            "datacontract": request.context if request.context else None,
            "session_id": request.sessionId,
        }

        # Let the agent decide what action to take
        logger.info("Agent analyzing request to decide action...")
        decision = agent.decide_action(request.message, context)
        
        logger.info(f"Agent decision: {decision.action_type} - {decision.reasoning}")
        
        if decision.action_type == "generate_contract":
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
                
                # Get source documents if available
                source_docs = None
                if hasattr(proposal_result, 'source_documents') and proposal_result.source_documents:
                    source_docs = [
                        {
                            "id": doc.get("id", ""),
                            "title": doc.get("title", ""),
                            "type": doc.get("type", ""),
                            "category": doc.get("category", ""),
                            "source": doc.get("source", ""),
                            "content": doc.get("content", "")[:500],
                            "tags": doc.get("tags", []),
                            "quality_score": doc.get("quality_score", 0.0)
                        }
                        for doc in proposal_result.source_documents
                    ]
                
                return ChatResponse(
                    response=response_msg,
                    proposal=proposal,
                    source_documents=source_docs
                )
                
            except ClientError as e:
                error_code = e.response.get('Error', {}).get('Code', '')
                error_msg = str(e)
                
                if 'ExpiredToken' in error_code or 'expired' in error_msg.lower():
                    raise HTTPException(
                        status_code=401,
                        detail="AWS_CREDENTIALS_EXPIRED"
                    )
                raise HTTPException(
                    status_code=500,
                    detail=f"AWS_ERROR: {error_msg}"
                )
        else:
            # Regular conversation (non-generation)
            response = agent.process_user_input(request.message, context)
            
            # source_documents are already dictionaries from RAG system
            source_docs = None
            if hasattr(response, 'source_documents') and response.source_documents:
                source_docs = [
                    {
                        "id": doc.get("id", ""),
                        "title": doc.get("title", ""),
                        "type": doc.get("type", ""),
                        "category": doc.get("category", ""),
                        "source": doc.get("source", ""),
                        "content": doc.get("content", "")[:500],  # Truncate for response
                        "tags": doc.get("tags", []),
                        "quality_score": doc.get("quality_score", 0.0)
                    }
                    for doc in response.source_documents
                ]
            
            return ChatResponse(
                response=response.message,
                source_documents=source_docs
            )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Chat error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/agent/validate", response_model=ValidateResponse)
async def validate_endpoint(request: ValidateRequest):
    """Validate ODCS contract."""
    try:
        # Parse content based on format
        if request.format == "json":
            contract_data = json.loads(request.content)
        else:  # yaml
            contract_data = yaml.safe_load(request.content)

        # Validate using Pydantic model
        DataContract(**contract_data)

        return ValidateResponse(valid=True, errors=[], warnings=[])

    except (json.JSONDecodeError, yaml.YAMLError) as e:
        return ValidateResponse(
            valid=False, errors=[f"Invalid {request.format.upper()}: {str(e)}"]
        )
    except ValidationError as e:
        errors = [f"{err['loc'][0]}: {err['msg']}" for err in e.errors()]
        return ValidateResponse(valid=False, errors=errors)
    except Exception as e:
        logger.error(f"Validation error: {e}")
        return ValidateResponse(valid=False, errors=[str(e)])


@app.get("/api/aws/status", response_model=AWSStatusResponse)
async def aws_status():
    """Check AWS credentials status."""
    try:
        sts = boto3.client("sts", region_name=config.aws.region)
        identity = sts.get_caller_identity()

        return AWSStatusResponse(
            valid=True,
            account_id=identity.get("Account"),
            user_arn=identity.get("Arn"),
            region=config.aws.region,
        )
    except NoCredentialsError:
        return AWSStatusResponse(
            valid=False, error="No AWS credentials found. Run: aws sso login"
        )
    except ClientError as e:
        error_code = e.response.get("Error", {}).get("Code", "")
        if "ExpiredToken" in error_code:
            return AWSStatusResponse(
                valid=False, error="AWS credentials expired. Run: aws sso login"
            )
        return AWSStatusResponse(valid=False, error=str(e))
    except Exception as e:
        return AWSStatusResponse(valid=False, error=str(e))


@app.post("/api/aws/reconnect")
async def aws_reconnect():
    """Reconnect to AWS by triggering SSO login."""
    try:
        import subprocess
        
        logger.info("Initiating AWS SSO login...")
        
        # Run AWS SSO login
        result = subprocess.run(
            ["aws", "sso", "login"],
            capture_output=True,
            text=True,
            timeout=30
        )
        
        if result.returncode == 0:
            logger.info("AWS SSO login successful")
            return {
                "success": True,
                "message": "AWS credentials refreshed successfully. Please wait while we verify..."
            }
        else:
            error_msg = result.stderr or result.stdout or "Unknown error"
            logger.error(f"AWS SSO login failed: {error_msg}")
            return {
                "success": False,
                "message": f"AWS login failed: {error_msg}"
            }
    except FileNotFoundError:
        logger.error("AWS CLI not found")
        return {
            "success": False,
            "message": "AWS CLI is not installed. Please install it first: https://aws.amazon.com/cli/"
        }
    except subprocess.TimeoutExpired:
        logger.error("AWS SSO login timed out")
        return {
            "success": False,
            "message": "AWS login timed out. Please try again."
        }
    except Exception as e:
        logger.error(f"AWS reconnect error: {e}")
        return {
            "success": False,
            "message": f"Failed to reconnect: {str(e)}"
        }


# Knowledge Base Endpoints

@app.post("/api/knowledge/upload")
async def upload_knowledge_document(
    file: UploadFile = File(...),
    title: str = Form(...),
    document_type: str = Form("documentation"),
    category: str = Form("general"),
    tags: str = Form("[]")
):
    """Upload a knowledge document file."""
    if not knowledge_base:
        raise HTTPException(status_code=503, detail="Knowledge base not initialized")
    
    try:
        # Read file content
        content = await file.read()
        content_str = content.decode('utf-8')
        
        # Parse tags
        tags_list = json.loads(tags) if tags else []
        
        # Determine format from filename
        file_ext = Path(file.filename).suffix.lower()
        if file_ext == '.md':
            content_format = ContentFormat.MARKDOWN
        elif file_ext == '.json':
            content_format = ContentFormat.JSON
        else:
            content_format = ContentFormat.TEXT
        
        # Create document
        doc_type = (
            DocumentType(document_type)
            if document_type in [t.value for t in DocumentType]
            else DocumentType.SPECIFICATION
        )
        
        metadata = DocumentMetadata(
            title=title,
            category_path=[category],
            tags=tags_list
        )
        
        document = KnowledgeDocument(
            id=Path(file.filename).stem,
            title=title,
            content=content_str,
            document_type=doc_type,
            content_format=content_format,
            metadata=metadata,
            file_path=str(knowledge_base.storage_path / file.filename)
        )
        
        # Add to knowledge base
        knowledge_base.add_document(document)
        
        logger.info(f"Uploaded document: {document.id}")
        
        return {
            "success": True,
            "document_id": document.id,
            "message": f"Document '{title}' uploaded successfully"
        }
        
    except Exception as e:
        logger.error(f"Upload error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/knowledge/create", response_model=KnowledgeDocumentResponse)
async def create_knowledge_document(request: KnowledgeDocumentRequest):
    """Create a new knowledge document from text."""
    if not knowledge_base:
        raise HTTPException(status_code=503, detail="Knowledge base not initialized")
    
    try:
        # Generate document ID from title
        doc_id = request.title.lower().replace(' ', '_').replace('-', '_')
        
        # Determine document type
        doc_type = (
            DocumentType(request.document_type)
            if request.document_type in [t.value for t in DocumentType]
            else DocumentType.SPECIFICATION
        )
        
        # Determine content format
        content_format = ContentFormat(request.format) if request.format in [f.value for f in ContentFormat] else ContentFormat.MARKDOWN
        
        # Create metadata
        metadata = DocumentMetadata(
            title=request.title,
            category_path=[request.category],
            tags=request.tags
        )
        
        # Create document
        document = KnowledgeDocument(
            id=doc_id,
            title=request.title,
            content=request.content,
            document_type=doc_type,
            content_format=content_format,
            metadata=metadata,
            file_path=str(knowledge_base.storage_path / f"{doc_id}.{request.format}")
        )
        
        # Add to knowledge base
        knowledge_base.add_document(document)
        
        logger.info(f"Created document: {document.id}")
        
        return KnowledgeDocumentResponse(
            id=document.id,
            title=document.title,
            document_type=document.document_type.value,
            category=request.category,
            tags=request.tags,
            created_at=document.created_at.isoformat(),
            ingested=True,  # Newly created documents are automatically ingested
            file_path=document.file_path
        )
        
    except Exception as e:
        logger.error(f"Create document error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/knowledge/documents", response_model=list[KnowledgeDocumentResponse])
async def list_knowledge_documents():
    """List all knowledge documents with ingestion status."""
    if not knowledge_base:
        raise HTTPException(status_code=503, detail="Knowledge base not initialized")
    
    try:
        documents = []
        
        # Get all documents from knowledge base
        for doc_id, doc in knowledge_base._documents.items():
            documents.append(KnowledgeDocumentResponse(
                id=doc.id,
                title=doc.title,
                document_type=doc.document_type.value,
                category=doc.metadata.category_path[0] if doc.metadata.category_path else "general",
                tags=doc.metadata.tags,
                created_at=doc.created_at.isoformat(),
                ingested=True,  # Documents in knowledge base are ingested
                file_path=doc.file_path
            ))
        
        # Check for files in storage that aren't ingested yet
        if knowledge_base.storage_path.exists():
            for file_path in knowledge_base.storage_path.glob("*.md"):
                if file_path.stem not in knowledge_base._documents:
                    documents.append(KnowledgeDocumentResponse(
                        id=file_path.stem,
                        title=file_path.stem.replace('_', ' ').title(),
                        document_type="documentation",
                        category="general",
                        tags=[],
                        created_at=datetime.fromtimestamp(file_path.stat().st_ctime).isoformat(),
                        ingested=False,
                        file_path=str(file_path)
                    ))
        
        return documents
        
    except Exception as e:
        logger.error(f"List documents error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/knowledge/status", response_model=IngestionStatusResponse)
async def get_ingestion_status():
    """Get ingestion status of all documents."""
    if not knowledge_base:
        raise HTTPException(status_code=503, detail="Knowledge base not initialized")
    
    try:
        documents = []
        ingested_count = 0
        not_ingested_count = 0
        
        # Get ingested documents
        for doc_id, doc in knowledge_base._documents.items():
            documents.append({
                "id": doc.id,
                "title": doc.title,
                "type": doc.document_type.value,
                "category": doc.metadata.category_path[0] if doc.metadata.category_path else "general",
                "ingested": True,
                "file_path": doc.file_path,
                "created_at": doc.created_at.isoformat()
            })
            ingested_count += 1
        
        # Check for non-ingested files
        if knowledge_base.storage_path.exists():
            for file_path in knowledge_base.storage_path.glob("*.md"):
                if file_path.stem not in knowledge_base._documents and file_path.name not in ["documents.json", "index.json"]:
                    documents.append({
                        "id": file_path.stem,
                        "title": file_path.stem.replace('_', ' ').title(),
                        "type": "documentation",
                        "category": "general",
                        "ingested": False,
                        "file_path": str(file_path),
                        "created_at": datetime.fromtimestamp(file_path.stat().st_ctime).isoformat()
                    })
                    not_ingested_count += 1
        
        return IngestionStatusResponse(
            total_documents=len(documents),
            ingested_count=ingested_count,
            not_ingested_count=not_ingested_count,
            documents=documents
        )
        
    except Exception as e:
        logger.error(f"Get status error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/knowledge/ingest/{document_id}")
async def ingest_document(document_id: str):
    """Ingest a document into the knowledge base."""
    if not knowledge_base:
        raise HTTPException(status_code=503, detail="Knowledge base not initialized")
    
    try:
        # Find the document file
        doc_file = knowledge_base.storage_path / f"{document_id}.md"
        if not doc_file.exists():
            doc_file = knowledge_base.storage_path / f"{document_id}.json"
        
        if not doc_file.exists():
            raise HTTPException(status_code=404, detail=f"Document file not found: {document_id}")
        
        # Read content
        with open(doc_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Determine format
        content_format = ContentFormat.MARKDOWN if doc_file.suffix == '.md' else ContentFormat.JSON
        
        # Create document
        metadata = DocumentMetadata(
            title=document_id.replace('_', ' ').title(),
            category_path=["general"],
            tags=[]
        )
        
        document = KnowledgeDocument(
            id=document_id,
            title=metadata.title,
            content=content,
            document_type=DocumentType.SPECIFICATION,
            content_format=content_format,
            metadata=metadata,
            file_path=str(doc_file)
        )
        
        # Add to knowledge base
        knowledge_base.add_document(document)
        
        logger.info(f"Ingested document: {document_id}")
        
        return {
            "success": True,
            "document_id": document_id,
            "message": f"Document '{document_id}' ingested successfully"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Ingest error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@app.delete("/api/knowledge/{document_id}")
async def delete_knowledge_document(document_id: str):
    """Delete a knowledge document."""
    if not knowledge_base:
        raise HTTPException(status_code=503, detail="Knowledge base not initialized")
    
    try:
        knowledge_base.delete_document(document_id)
        
        logger.info(f"Deleted document: {document_id}")
        
        return {
            "success": True,
            "message": f"Document '{document_id}' deleted successfully"
        }
        
    except Exception as e:
        logger.error(f"Delete error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


# Template Endpoints


class TemplateResponse(BaseModel):
    """Template response model."""

    id: str
    name: str
    description: str
    category: dict
    version: str
    created_by: str
    created_at: str
    updated_at: str | None
    is_custom: bool
    usage_count: int
    popularity_score: float
    average_rating: float | None


class TemplateCategoryResponse(BaseModel):
    """Template category response."""

    name: str
    industry: str | None
    use_case: str
    complexity_level: str
    count: int


# Initialize template manager on startup
template_manager = None


@app.on_event("startup")
async def init_template_manager():
    """Initialize template manager."""
    global template_manager
    try:
        from backend.storage.local import LocalFileStorage
        from backend.storage.template_storage import LocalTemplateStorage
        from backend.templates.manager import TemplateManager

        file_storage = LocalFileStorage(base_path="data")
        template_storage = LocalTemplateStorage(
            file_storage=file_storage, templates_dir=config.templates_dir
        )
        template_manager = TemplateManager(storage=template_storage)
        logger.info("Template manager initialized successfully")
    except Exception as e:
        logger.error(f"Failed to initialize template manager: {e}")


@app.get("/api/templates", response_model=list[TemplateResponse])
async def list_templates(
    category: str | None = None,
    industry: str | None = None,
    complexity: str | None = None,
    search: str | None = None,
):
    """List all templates with optional filters."""
    if not template_manager:
        raise HTTPException(status_code=503, detail="Template manager not initialized")

    try:
        from backend.templates.models import ComplexityLevel

        # Convert complexity string to enum if provided
        complexity_level = None
        if complexity:
            try:
                complexity_level = ComplexityLevel(complexity.lower())
            except ValueError:
                raise HTTPException(
                    status_code=400, detail=f"Invalid complexity level: {complexity}"
                )

        # Search templates if query provided
        if search:
            templates = template_manager.search_templates(
                query=search, category_filter=category, industry_filter=industry
            )
        else:
            # List templates with filters
            templates = template_manager.get_templates_by_category(
                category_name=category,
                industry=industry,
                complexity_level=complexity_level,
            )

        # Convert to response format
        response = []
        for template in templates:
            response.append(
                TemplateResponse(
                    id=template.id,
                    name=template.name,
                    description=template.description,
                    category=template.category.model_dump(),
                    version=template.version,
                    created_by=template.created_by,
                    created_at=template.created_at.isoformat(),
                    updated_at=(
                        template.updated_at.isoformat() if template.updated_at else None
                    ),
                    is_custom=template.is_custom,
                    usage_count=template.usage_metrics.usage_count,
                    popularity_score=template.get_popularity_score(),
                    average_rating=template.get_average_rating(),
                )
            )

        logger.info(f"Listed {len(response)} templates")
        return response

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"List templates error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/templates/{template_id}")
async def get_template(template_id: str):
    """Get a specific template by ID."""
    if not template_manager:
        raise HTTPException(status_code=503, detail="Template manager not initialized")

    try:
        template = template_manager.get_template(template_id)

        return {
            "id": template.id,
            "name": template.name,
            "description": template.description,
            "category": template.category.model_dump(),
            "content": template.content,
            "version": template.version,
            "created_by": template.created_by,
            "created_at": template.created_at.isoformat(),
            "updated_at": (
                template.updated_at.isoformat() if template.updated_at else None
            ),
            "is_custom": template.is_custom,
            "base_template_id": template.base_template_id,
            "usage_metrics": template.usage_metrics.model_dump(),
            "popularity_score": template.get_popularity_score(),
            "average_rating": template.get_average_rating(),
        }

    except Exception as e:
        if "not found" in str(e).lower():
            raise HTTPException(status_code=404, detail=f"Template not found: {template_id}")
        logger.error(f"Get template error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/templates/categories/list", response_model=list[TemplateCategoryResponse])
async def list_template_categories():
    """Get available template categories with counts."""
    if not template_manager:
        raise HTTPException(status_code=503, detail="Template manager not initialized")

    try:
        # Get all templates
        all_templates = template_manager.get_templates_by_category()

        # Group by category
        categories_map = {}
        for template in all_templates:
            key = (
                template.category.name,
                template.category.industry,
                template.category.use_case,
                template.category.complexity_level.value,
            )

            if key not in categories_map:
                categories_map[key] = {
                    "name": template.category.name,
                    "industry": template.category.industry,
                    "use_case": template.category.use_case,
                    "complexity_level": template.category.complexity_level.value,
                    "count": 0,
                }

            categories_map[key]["count"] += 1

        # Convert to response format
        response = [
            TemplateCategoryResponse(**cat_data)
            for cat_data in categories_map.values()
        ]

        # Sort by count descending
        response.sort(key=lambda x: x.count, reverse=True)

        logger.info(f"Listed {len(response)} template categories")
        return response

    except Exception as e:
        logger.error(f"List categories error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/templates/{template_id}/use")
async def record_template_usage(template_id: str):
    """Record usage of a template."""
    if not template_manager:
        raise HTTPException(status_code=503, detail="Template manager not initialized")

    try:
        template_manager.record_template_usage(template_id)

        return {
            "success": True,
            "message": f"Usage recorded for template: {template_id}",
        }

    except Exception as e:
        logger.error(f"Record usage error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


class RatingRequest(BaseModel):
    """Rating request."""

    rating: float


@app.post("/api/templates/{template_id}/rate")
async def rate_template(template_id: str, request: RatingRequest):
    """Add a rating for a template."""
    if not template_manager:
        raise HTTPException(status_code=503, detail="Template manager not initialized")

    try:
        if not 1.0 <= request.rating <= 5.0:
            raise HTTPException(
                status_code=400, detail="Rating must be between 1.0 and 5.0"
            )

        template_manager.add_template_rating(template_id, request.rating)

        return {
            "success": True,
            "message": f"Rating added for template: {template_id}",
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Rate template error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
