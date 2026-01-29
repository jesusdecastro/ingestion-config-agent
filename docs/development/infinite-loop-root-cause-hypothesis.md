# Hipótesis sobre el Loop Infinito del Agente

**Fecha**: 2026-01-29  
**Pregunta Clave**: ¿Por qué el agente entra en un loop infinito? ¿Es realmente necesaria la tool?

## Análisis de Todas las Partes Involucradas

### 1. El System Prompt - SOSPECHOSO PRINCIPAL 🔴

**Evidencia del problema**:
```python
# En professional_prompts.py líneas 80-95
⚠️ CRITICAL STOP RULES - READ CAREFULLY ⚠️

**MANDATORY TOOL CALL BEHAVIOR:**
1. **Call update_editor_content tool EXACTLY ONCE per user request**
2. **STOP GENERATION IMMEDIATELY after the tool returns success**
3. **Do NOT continue thinking, analyzing, or generating text after calling the tool**
4. **Do NOT call the tool multiple times - ONE CALL ONLY**
5. **When tool returns {"stop_generation": True}, you MUST STOP NOW**
```

**HIPÓTESIS #1: El prompt está CAUSANDO el problema**

El prompt tiene **instrucciones contradictorias**:
- Por un lado dice "STOP IMMEDIATELY after calling the tool"
- Por otro lado dice "When tool returns {stop_generation: True}, you MUST STOP NOW"

**Problema**: Claude NO puede leer el return value de la tool hasta que Strands se lo pase en el siguiente mensaje. Entonces:

1. Claude llama tool con contenido vacío
2. Tool retorna `{"stop_generation": True}`
3. Strands añade el resultado a la conversación
4. Claude ve el resultado y piensa "ah, debo parar"
5. Pero el prompt también dice "call tool EXACTLY ONCE"
6. Claude se confunde: ¿ya llamé la tool? ¿debo parar? ¿o debo llamarla de nuevo?
7. **Loop infinito**

**Evidencia adicional**: El prompt tiene DEMASIADAS instrucciones sobre "STOP":
- 5 reglas diferentes sobre cuándo parar
- Múltiples secciones repitiendo lo mismo
- Lenguaje agresivo ("CRITICAL", "MANDATORY", "STOP NOW")

**Esto es un anti-patrón**: Cuando le dices a un LLM "NO HAGAS X" repetidamente, a menudo hace exactamente X.

### 2. La Tool como Mecanismo de Comunicación - CUESTIONABLE 🟡

**Pregunta**: ¿Es la tool la forma correcta de comunicar datos al IDE?

**Análisis de alternativas**:

#### Opción A: Tool (Actual) ❌
```
User → Frontend → Node → Python Bridge → Agent → Tool → Store in memory → Return
                                                    ↓
                                          Loop continues...
```

**Problemas**:
- Tool no puede parar el loop (solo el model puede)
- Tool return value no es visible para Claude inmediatamente
- Requiere lógica compleja de "stop generation"
- Propenso a loops infinitos

#### Opción B: Respuesta Estructurada ✅
```
User → Frontend → Node → Python Bridge → Agent → Generate response with YAML
                                                    ↓
                                          Backend parsea YAML del response
                                                    ↓
                                          Extrae ODCS contract
                                                    ↓
                                          Envía a Frontend como proposal
```

**Ventajas**:
- No requiere tools
- El agente simplemente genera texto (su función natural)
- Backend parsea el texto y extrae el ODCS
- No hay loops porque no hay tool calls
- Más simple, más robusto

#### Opción C: Structured Output (Strands) ✅✅
```python
from pydantic import BaseModel

class ODCSProposal(BaseModel):
    content: str  # YAML/JSON del contract
    reason: str   # Explicación de cambios
    
# En el agente
result = agent.structured_output(
    prompt=user_message,
    output_model=ODCSProposal
)

# result.structured_output contiene el ODCSProposal validado
```

**Ventajas**:
- Strands tiene soporte nativo para structured output
- No usa tools, usa el model directamente
- Garantiza formato correcto (Pydantic validation)
- No hay loops porque no hay agentic loop
- Es el patrón recomendado por Strands para este caso

### 3. Configuración del Agente - POSIBLE PROBLEMA 🟡

**Código actual**:
```python
self.agent = Agent(
    model=model,
    tools=[...],  # 6 tools registradas
    system_prompt=self._get_system_prompt(),
)
```

**Problemas potenciales**:

1. **No hay límite de iteraciones**:
   - Strands por defecto permite loops infinitos
   - No hay `max_iterations` configurado
   - No hay timeout

2. **Demasiadas tools**:
   - 6 tools registradas
   - Claude puede confundirse sobre cuál usar
   - Más tools = más probabilidad de loops

3. **System prompt demasiado largo**:
   - ~200 líneas de instrucciones
   - Múltiples secciones contradictorias
   - Claude puede perder el foco

### 4. El Backend como Parser - SOLUCIÓN ELEGANTE ✅

**Hipótesis**: El backend debería captar la salida del agente y parsearla

**Implementación propuesta**:

```python
# En python_bridge.py
@app.post("/agent/chat")
async def chat(request: ChatRequest):
    # Llamar al agente SIN tools
    result = agent(request.message, context=context)
    
    # Parsear la respuesta para extraer ODCS
    response_text = str(result)
    
    # Buscar bloques YAML/JSON en la respuesta
    odcs_content = extract_odcs_from_response(response_text)
    
    if odcs_content:
        # Validar el ODCS extraído
        validation = validate_odcs(odcs_content)
        
        if validation.valid:
            # Crear proposal
            return ChatResponse(
                response=response_text,
                proposal=ProposalData(
                    newContent=odcs_content,
                    reason="Generated ODCS contract",
                    originalContent=request.context or ""
                )
            )
    
    # Respuesta normal sin proposal
    return ChatResponse(response=response_text)

def extract_odcs_from_response(text: str) -> str | None:
    """Extrae bloques YAML/JSON de la respuesta del agente."""
    import re
    
    # Buscar bloques de código YAML
    yaml_pattern = r'```(?:yaml|yml)\n(.*?)\n```'
    matches = re.findall(yaml_pattern, text, re.DOTALL)
    
    if matches:
        return matches[0]
    
    # Buscar bloques de código JSON
    json_pattern = r'```(?:json)?\n(.*?)\n```'
    matches = re.findall(json_pattern, text, re.DOTALL)
    
    if matches:
        return matches[0]
    
    return None
```

**Ventajas de este enfoque**:
- ✅ No requiere tools
- ✅ No hay loops infinitos
- ✅ El agente hace lo que mejor sabe: generar texto
- ✅ El backend hace lo que mejor sabe: parsear y validar
- ✅ Separación de responsabilidades clara
- ✅ Más fácil de debuggear
- ✅ Más robusto

## Hipótesis Ordenadas por Probabilidad

### 🔴 HIPÓTESIS #1: System Prompt Contradictorio (90% probable)

**Problema**: El prompt tiene instrucciones contradictorias sobre cuándo parar.

**Evidencia**:
- Múltiples secciones diciendo "STOP"
- Instrucciones sobre leer return values que Claude no puede ver
- Lenguaje agresivo que confunde al modelo

**Solución**:
1. Simplificar el prompt drásticamente
2. Eliminar todas las instrucciones sobre "STOP"
3. Dejar que el modelo genere naturalmente

### 🟡 HIPÓTESIS #2: Tool es el Mecanismo Incorrecto (80% probable)

**Problema**: Usar una tool para comunicar datos al IDE es un anti-patrón.

**Evidencia**:
- Tools están diseñadas para ACCIONES (llamar APIs, leer archivos)
- No para COMUNICACIÓN (pasar datos al frontend)
- Strands tiene structured_output para esto

**Solución**:
1. Eliminar `_update_editor_content_tool`
2. Usar `agent.structured_output()` con Pydantic model
3. O parsear la respuesta en el backend

### 🟡 HIPÓTESIS #3: Falta Configuración de Límites (70% probable)

**Problema**: No hay límites en el agentic loop.

**Evidencia**:
- No hay `max_iterations` configurado
- No hay timeout
- Strands permite loops infinitos por defecto

**Solución**:
```python
self.agent = Agent(
    model=model,
    tools=[...],
    system_prompt=prompt,
    max_iterations=5,  # Límite de iteraciones
)
```

### 🟢 HIPÓTESIS #4: Contenido Vacío es Síntoma, No Causa (60% probable)

**Problema**: El agente llama la tool con contenido vacío porque está confundido.

**Evidencia**:
- El prompt dice "call tool EXACTLY ONCE"
- Claude intenta cumplir pero no sabe qué contenido poner
- Llama la tool con vacío para "cumplir" la instrucción

**Solución**: Arreglar el prompt y el mecanismo de comunicación.

## Recomendación Final

### Solución Propuesta: Eliminar la Tool Completamente

**Paso 1: Usar Structured Output**

```python
from pydantic import BaseModel

class ODCSProposal(BaseModel):
    """Propuesta de ODCS contract."""
    content: str  # YAML completo del contract
    reason: str   # Explicación de cambios
    format: str = "yaml"  # yaml o json

class ODCSAgent:
    def generate_contract(self, user_message: str, context: dict) -> ODCSProposal:
        """Genera un ODCS contract usando structured output."""
        
        prompt = f"""Generate a complete ODCS DataContract based on this request:
{user_message}

Current context:
{context.get('datacontract', 'None')}

Return a complete ODCS contract in YAML format with all required sections.
"""
        
        # Usar structured_output en lugar de tools
        result = self.agent.structured_output(
            prompt=prompt,
            output_model=ODCSProposal,
            context=context
        )
        
        return result.structured_output
```

**Paso 2: Backend Procesa el Structured Output**

```python
@app.post("/agent/chat")
async def chat(request: ChatRequest):
    try:
        # Generar contract con structured output
        proposal = agent.generate_contract(
            request.message,
            context={"datacontract": request.context}
        )
        
        # Validar el ODCS
        validation = validate_odcs(proposal.content)
        
        if not validation.valid:
            return ChatResponse(
                response=f"Generated contract has errors: {validation.errors}",
                proposal=None
            )
        
        # Retornar con proposal
        return ChatResponse(
            response=f"I've generated an ODCS contract. {proposal.reason}",
            proposal=ProposalData(
                newContent=proposal.content,
                reason=proposal.reason,
                originalContent=request.context or ""
            )
        )
        
    except Exception as e:
        logger.error(f"Error generating contract: {e}")
        return ChatResponse(
            response=f"Error: {str(e)}",
            proposal=None
        )
```

**Ventajas**:
- ✅ No hay tools = no hay loops
- ✅ Structured output garantiza formato correcto
- ✅ Validación en el backend
- ✅ Separación de responsabilidades
- ✅ Más simple, más robusto
- ✅ Más fácil de debuggear

### Solución Alternativa: Parsear Respuesta Normal

Si structured_output no funciona, simplemente parsear la respuesta:

```python
@app.post("/agent/chat")
async def chat(request: ChatRequest):
    # Llamar agente sin tools
    result = agent(request.message, context=context)
    response_text = str(result)
    
    # Buscar YAML/JSON en la respuesta
    odcs_content = extract_yaml_from_text(response_text)
    
    if odcs_content and validate_odcs(odcs_content).valid:
        return ChatResponse(
            response=response_text,
            proposal=ProposalData(
                newContent=odcs_content,
                reason="Generated from agent response",
                originalContent=request.context or ""
            )
        )
    
    return ChatResponse(response=response_text)
```

## Conclusión

**El problema NO es técnico de Strands, es de diseño arquitectónico.**

1. **La tool es innecesaria** - El agente debería generar texto, no llamar tools
2. **El prompt está mal diseñado** - Demasiadas instrucciones contradictorias
3. **El backend debería parsear** - Es su responsabilidad extraer y validar ODCS

**Solución recomendada**: Eliminar la tool, usar structured_output o parsear la respuesta.

**Tiempo estimado**: 2-3 horas de implementación vs semanas intentando arreglar el loop.
