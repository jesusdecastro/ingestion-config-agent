# Plan de Implementación: Refactor Agent sin Tools

**Fecha**: 2026-01-29  
**Objetivo**: Eliminar el loop infinito usando structured output en lugar de tools  
**Tiempo Estimado**: 2-3 horas

## Arquitectura Propuesta

```
┌─────────────┐
│   React     │  User: "Crea un ODCS"
│  Frontend   │
└──────┬──────┘
       │ POST /api/agent/chat
       │ { message, context }
       ▼
┌─────────────┐
│   Node.js   │  Proxy + WebSocket
│   Backend   │
└──────┬──────┘
       │ POST /agent/chat
       │ { message, context }
       ▼
┌─────────────┐
│   Python    │  FastAPI Bridge
│   Bridge    │
└──────┬──────┘
       │
       ▼
┌─────────────┐
│   Strands   │  Agent.structured_output()
│    Agent    │  → ODCSProposal (Pydantic)
└──────┬──────┘
       │
       ▼
┌─────────────┐
│  Bedrock    │  Claude 4.5 Sonnet
│   Claude    │  Genera ODCS en YAML
└─────────────┘
```

## Fase 1: Backend Python - Structured Output

### 1.1 Crear Modelo Pydantic para Propuestas

**Archivo**: `src/odcs_agent/models/agent_models.py`

```python
from pydantic import BaseModel, Field

class ODCSProposal(BaseModel):
    """Propuesta de ODCS DataContract generada por el agente."""
    
    content: str = Field(
        ...,
        description="Complete ODCS DataContract in YAML or JSON format"
    )
    
    reason: str = Field(
        ...,
        description="Brief explanation of what was generated or modified"
    )
    
    format: str = Field(
        default="yaml",
        description="Format of the content: 'yaml' or 'json'"
    )
    
    validation_passed: bool = Field(
        default=False,
        description="Whether the contract passed validation"
    )
```

### 1.2 Refactorizar ODCSAgent

**Archivo**: `src/odcs_agent/agent/odcs_agent.py`

**Cambios**:
1. Eliminar `_update_editor_content_tool`
2. Eliminar tracking de `_modified_content`
3. Añadir método `generate_contract_structured()`
4. Simplificar system prompt (eliminar instrucciones de STOP)
5. Mantener otras tools útiles (validate, search, etc.)

```python
class ODCSAgent:
    def __init__(self, ...):
        # ... existing code ...
        
        # Remove editor tracking
        # self._modified_content = None
        # self._modification_reason = None
        
    def _initialize_agent(self):
        """Initialize agent WITHOUT update_editor_content_tool."""
        model = BedrockModel(...)
        
        self.agent = Agent(
            model=model,
            tools=[
                # Keep useful tools
                self._validate_datacontract_tool,
                self._search_odcs_documentation_tool,
                self._load_template_tool,
                self._suggest_field_values_tool,
                self._analyze_section_tool,
                # REMOVE: self._update_editor_content_tool
            ],
            system_prompt=self._get_simplified_system_prompt(),
        )
    
    def generate_contract_structured(
        self,
        user_message: str,
        context: dict[str, Any] | None = None
    ) -> ODCSProposal:
        """
        Generate ODCS contract using structured output.
        
        :param user_message: User's request
        :param context: Current editor context
        :returns: ODCSProposal with validated content
        """
        from ..models.agent_models import ODCSProposal
        
        # Build enhanced prompt
        prompt = self._build_generation_prompt(user_message, context)
        
        # Use structured_output instead of tools
        result = self.agent.structured_output(
            prompt=prompt,
            output_model=ODCSProposal,
            context=context or {}
        )
        
        # Validate the generated contract
        if result.structured_output:
            proposal = result.structured_output
            validation = self._validate_contract_content(proposal.content)
            proposal.validation_passed = validation.is_valid
            return proposal
        
        raise ValueError("Failed to generate structured output")
    
    def _build_generation_prompt(
        self,
        user_message: str,
        context: dict[str, Any] | None
    ) -> str:
        """Build prompt for contract generation."""
        current_content = ""
        if context and context.get("datacontract"):
            import yaml
            current_content = yaml.dump(context["datacontract"])
        
        return f"""Generate a complete ODCS DataContract based on this request:

USER REQUEST: {user_message}

CURRENT CONTENT:
{current_content if current_content else "None - creating new contract"}

REQUIREMENTS:
1. Generate a COMPLETE ODCS contract in YAML format
2. Include ALL required sections: metadata, scheduling, technical_ingestion, functional_ingestion
3. Use valid ODCS specification v1.0.0
4. Ensure all required fields are present
5. Provide a clear explanation of what you generated

Return the complete contract in the 'content' field and explanation in 'reason' field.
"""
    
    def _validate_contract_content(self, content: str) -> ValidationResult:
        """Validate ODCS contract content."""
        import yaml
        try:
            contract_data = yaml.safe_load(content)
            return self._validate_datacontract_tool(contract_data)
        except Exception as e:
            return ValidationResult(
                is_valid=False,
                errors=[ValidationError(field="general", message=str(e))]
            )
```

### 1.3 Simplificar System Prompt

**Archivo**: `src/odcs_agent/agent/professional_prompts.py`

**Cambios**:
1. Eliminar TODAS las instrucciones sobre "STOP"
2. Eliminar referencias a `update_editor_content_tool`
3. Simplificar a instrucciones claras y directas

```python
def get_simplified_system_prompt(language: str = "en") -> str:
    """Get simplified system prompt without tool-specific instructions."""
    
    return """You are a professional ODCS (Open Data Contract Standard) assistant.

MISSION:
Help users create accurate, validated DataContracts for Databricks and AWS environments.

COMMUNICATION:
- Professional and focused
- Clear, concise explanations
- Technical accuracy
- Minimal emoji (only ✅ ❌ ⚠️)

RESPONSIBILITIES:
1. Generate complete ODCS DataContracts in YAML format
2. Validate contracts against ODCS specification
3. Provide clear explanations of generated content
4. Answer questions about ODCS concepts

ODCS STRUCTURE:
- metadata: Contract identity, versioning, ownership
- scheduling: Orchestration configuration
- technical_ingestion: Source connections
- functional_ingestion: Data transformation

AVAILABLE TOOLS:
- validate_datacontract: Validate contract structure
- search_odcs_documentation: Find ODCS documentation
- load_template: Get template examples
- suggest_field_values: Get field suggestions
- analyze_section: Analyze section completeness

When generating contracts:
1. Include ALL required sections
2. Use valid YAML syntax
3. Follow ODCS specification v1.0.0
4. Provide clear explanations

LANGUAGE: Respond in {language} with clear, professional language.
"""
```

### 1.4 Actualizar Python Bridge

**Archivo**: `apps/api/python_bridge.py`

**Cambios**:
1. Usar `generate_contract_structured()` en lugar de streaming con tools
2. Manejar `ODCSProposal` directamente
3. Simplificar lógica de propuestas

```python
from odcs_agent.models.agent_models import ODCSProposal

@app.post("/agent/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """Process chat with structured output."""
    global agent
    
    if agent is None:
        raise HTTPException(status_code=503, detail="Agent not initialized")
    
    try:
        # Prepare context
        context = {}
        if request.context:
            try:
                context["datacontract"] = yaml.safe_load(request.context)
                context["format"] = "yaml"
            except:
                context["editor_content"] = request.context
        
        if request.sessionId:
            context["session_id"] = request.sessionId
        
        # Detect if user wants to generate/modify contract
        is_generation_request = any(
            keyword in request.message.lower()
            for keyword in ["crea", "genera", "haz", "create", "generate", "make", "modifica", "modify", "actualiza", "update"]
        )
        
        if is_generation_request:
            # Use structured output for contract generation
            logger.info("Generating contract with structured output")
            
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
                response_msg = f"✅ I've generated a valid ODCS contract. {proposal_result.reason}\n\nReview the proposed changes below and click Accept to apply them."
            else:
                response_msg = f"⚠️ I've generated an ODCS contract but it has validation issues. {proposal_result.reason}\n\nReview and fix the issues before accepting."
            
            return ChatResponse(
                response=response_msg,
                proposal=proposal
            )
        
        else:
            # Regular conversation (questions, help, etc.)
            logger.info("Processing regular conversation")
            
            result = agent.process_user_input(request.message, context)
            
            return ChatResponse(
                response=result.message,
                proposal=None
            )
    
    except Exception as e:
        logger.error(f"Chat processing error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e)) from e
```

## Fase 2: Backend Node.js - Sin Cambios Necesarios

**Archivo**: `apps/api/src/routes/agent.ts`

**Estado**: ✅ No requiere cambios

El backend Node.js ya está preparado para manejar propuestas:
- Recibe `{ response, proposal }` del Python bridge
- Pasa el proposal al frontend
- WebSocket funciona correctamente

## Fase 3: Frontend React - Verificación

**Archivo**: `apps/web/src/stores/editorStore.ts`

**Estado**: ✅ Verificar que maneja propuestas correctamente

```typescript
// Debe tener algo como:
interface EditorState {
  content: string;
  pendingProposal: {
    newContent: string;
    reason: string;
    originalContent: string;
  } | null;
}

// Y métodos:
acceptProposal(): void
rejectProposal(): void
```

## Fase 4: Testing

### 4.1 Test Unitario - Structured Output

**Archivo**: `tests/unit/agent/test_structured_output.py`

```python
import pytest
from odcs_agent.agent.odcs_agent import ODCSAgent
from odcs_agent.models.agent_models import ODCSProposal

def test_generate_contract_structured():
    """Test contract generation with structured output."""
    agent = ODCSAgent()
    
    result = agent.generate_contract_structured(
        "Create a customer data pipeline contract",
        context={}
    )
    
    assert isinstance(result, ODCSProposal)
    assert result.content
    assert result.reason
    assert "metadata" in result.content
    assert "scheduling" in result.content

def test_no_infinite_loop():
    """Test that generation doesn't loop infinitely."""
    import time
    agent = ODCSAgent()
    
    start = time.time()
    result = agent.generate_contract_structured(
        "Create a simple contract",
        context={}
    )
    duration = time.time() - start
    
    # Should complete in < 30 seconds
    assert duration < 30
    assert result.content
```

### 4.2 Test de Integración

**Archivo**: `tests/integration/test_agent_no_loop.py`

```python
import pytest
import requests

def test_chat_endpoint_no_loop():
    """Test that chat endpoint doesn't loop infinitely."""
    response = requests.post(
        "http://localhost:8000/agent/chat",
        json={
            "message": "Crea un ODCS para customer data",
            "context": None
        },
        timeout=30  # Should complete in 30 seconds
    )
    
    assert response.status_code == 200
    data = response.json()
    
    assert "response" in data
    assert "proposal" in data
    
    if data["proposal"]:
        assert "newContent" in data["proposal"]
        assert "reason" in data["proposal"]
```

## Fase 5: Monitoreo y Logging

### 5.1 Añadir Métricas

**Archivo**: `apps/api/python_bridge.py`

```python
import time

@app.post("/agent/chat")
async def chat(request: ChatRequest):
    start_time = time.time()
    
    try:
        # ... existing code ...
        
        duration = time.time() - start_time
        logger.info(f"Chat request completed in {duration:.2f}s")
        
        # Log metrics
        if proposal:
            logger.info(f"Proposal generated: {len(proposal.newContent)} chars")
        
        return response
        
    except Exception as e:
        duration = time.time() - start_time
        logger.error(f"Chat request failed after {duration:.2f}s: {e}")
        raise
```

## Checklist de Implementación

### Backend Python
- [ ] Crear `ODCSProposal` model en `models/agent_models.py`
- [ ] Refactorizar `ODCSAgent`:
  - [ ] Eliminar `_update_editor_content_tool`
  - [ ] Añadir `generate_contract_structured()`
  - [ ] Simplificar `_initialize_agent()`
- [ ] Simplificar system prompt en `professional_prompts.py`
- [ ] Actualizar `python_bridge.py`:
  - [ ] Usar `generate_contract_structured()`
  - [ ] Detectar requests de generación
  - [ ] Manejar propuestas correctamente

### Testing
- [ ] Crear tests unitarios para structured output
- [ ] Crear test de no-loop infinito
- [ ] Test de integración end-to-end
- [ ] Verificar timeout < 30 segundos

### Frontend (Verificación)
- [ ] Verificar que `editorStore` maneja propuestas
- [ ] Verificar botones Accept/Reject funcionan
- [ ] Test manual en UI

### Documentación
- [ ] Actualizar README con nueva arquitectura
- [ ] Documentar cambios en CHANGELOG
- [ ] Crear guía de troubleshooting

## Rollback Plan

Si algo falla:

1. **Git revert** a commit anterior
2. **Restaurar** `_update_editor_content_tool`
3. **Volver** a system prompt anterior

Comando:
```bash
git log --oneline -10  # Ver últimos commits
git revert <commit-hash>  # Revertir cambios
```

## Métricas de Éxito

- ✅ No loops infinitos (timeout < 30s)
- ✅ Propuestas generadas correctamente
- ✅ Validación funciona
- ✅ UI muestra propuestas
- ✅ Accept/Reject funcionan
- ✅ Tests pasan

## Tiempo Estimado por Fase

| Fase | Tiempo | Prioridad |
|------|--------|-----------|
| 1. Backend Python | 1.5h | 🔴 Alta |
| 2. Backend Node | 0h | ✅ No necesario |
| 3. Frontend React | 0.5h | 🟡 Media |
| 4. Testing | 0.5h | 🟡 Media |
| 5. Monitoreo | 0.5h | 🟢 Baja |
| **TOTAL** | **3h** | |

## Orden de Ejecución

1. ✅ Crear plan (este documento)
2. ⏳ Fase 1.1: Crear `ODCSProposal` model
3. ⏳ Fase 1.2: Refactorizar `ODCSAgent`
4. ⏳ Fase 1.3: Simplificar system prompt
5. ⏳ Fase 1.4: Actualizar Python bridge
6. ⏳ Fase 4: Crear tests
7. ⏳ Fase 3: Verificar frontend
8. ⏳ Test manual end-to-end
9. ⏳ Documentar cambios

**Estado**: Plan completo, listo para ejecutar
