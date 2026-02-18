# Knowledge Base - Guía de Testing

**Fecha**: 30 de enero de 2026  
**Propósito**: Verificar funcionalidad completa de Knowledge Base Management UI

## Pre-requisitos

### Servicios Corriendo
Verificar que los 3 servicios estén activos:
```powershell
# Si no están corriendo, lanzar con:
.\make.ps1 web-full
```

Servicios esperados:
- ✅ Python Bridge: http://localhost:8000
- ✅ Node.js API: http://localhost:3000
- ✅ React Frontend: http://localhost:5173

### Verificar Health
```bash
# Python Bridge
curl http://localhost:8000/health

# Debería retornar:
{
  "status": "healthy",
  "agent_initialized": true,
  "knowledge_base_initialized": true,
  "timestamp": "..."
}
```

## Escenarios de Testing

### 1. Acceso a la Página

**Pasos**:
1. Abrir navegador en http://localhost:5173
2. Click en "Knowledge Base" en la barra lateral

**Resultado Esperado**:
- ✅ Página carga sin errores
- ✅ Se muestra header "Knowledge Base"
- ✅ Se muestran estadísticas (Total, Ingested, Not Ingested)
- ✅ Se muestra grid de documentos (puede estar vacío)
- ✅ Botones visibles: "Storage Path", "Refresh", "New Document", "Upload File"

### 2. Subir Archivo Markdown

**Pasos**:
1. Click en "Upload File" (botón rojo)
2. Seleccionar archivo `.md` de tu PC
3. Completar formulario:
   - Title: "Test Document"
   - Type: "Documentation"
   - Category: "test"
   - Tags: "test, markdown"
4. Click "Upload"

**Resultado Esperado**:
- ✅ Modal se cierra
- ✅ Documento aparece en el grid
- ✅ Indicador verde ✓ (ingested)
- ✅ Metadata correcta (title, type, category, tags)
- ✅ Estadísticas actualizadas

**Verificar en Backend**:
```bash
# Verificar archivo creado
ls data/knowledge_base/test/

# Debería mostrar: test_document.md
```

### 3. Crear Documento Inline

**Pasos**:
1. Click en "New Document" (botón azul)
2. Completar formulario:
   - Title: "Inline Test"
   - Format: "Markdown"
   - Type: "Tutorial"
   - Category: "examples"
   - Tags: "inline, test"
   - Content: 
     ```markdown
     # Test Document
     
     This is a test document created inline.
     
     ## Features
     - Feature 1
     - Feature 2
     ```
3. Click "Create Document"

**Resultado Esperado**:
- ✅ Modal se cierra
- ✅ Documento aparece en el grid
- ✅ Indicador verde ✓ (ingested)
- ✅ Metadata correcta
- ✅ Estadísticas actualizadas

### 4. Verificar Documentos No Ingestados

**Preparación**:
```bash
# Crear archivo manualmente sin ingestar
echo "# Manual Document" > data/knowledge_base/manual_test.md
```

**Pasos**:
1. Click en "Refresh"
2. Buscar documento "manual_test"

**Resultado Esperado**:
- ✅ Documento aparece en el grid
- ✅ Indicador rojo ✗ (not ingested)
- ✅ Botón "Ingest" visible
- ✅ Estadísticas muestran "Not Ingested: 1"

### 5. Ingestar Documento

**Pasos**:
1. Localizar documento con indicador rojo ✗
2. Click en botón "Ingest" (verde)
3. Esperar respuesta

**Resultado Esperado**:
- ✅ Indicador cambia a verde ✓
- ✅ Botón "Ingest" desaparece
- ✅ Estadísticas actualizadas
- ✅ Documento disponible para el agente

### 6. Eliminar Documento

**Pasos**:
1. Localizar cualquier documento
2. Click en botón "Delete" (rojo)
3. Confirmar en diálogo

**Resultado Esperado**:
- ✅ Documento desaparece del grid
- ✅ Estadísticas actualizadas
- ✅ Archivo eliminado del storage

**Verificar en Backend**:
```bash
# Verificar archivo eliminado
ls data/knowledge_base/test/
# No debería mostrar el archivo eliminado
```

### 7. Configurar Storage Path

**Pasos**:
1. Click en "Storage Path"
2. Ver path actual
3. Click "Close"

**Resultado Esperado**:
- ✅ Modal muestra path actual
- ✅ Mensaje indica que cambios requieren reinicio
- ✅ Modal se cierra correctamente

### 8. Verificar Tipos de Archivo

**Pasos**:
1. Subir archivo `.json`:
   ```json
   {
     "test": "data",
     "example": true
   }
   ```
2. Subir archivo `.txt`:
   ```
   Plain text document
   for testing purposes
   ```

**Resultado Esperado**:
- ✅ Ambos archivos se suben correctamente
- ✅ Formato detectado automáticamente
- ✅ Documentos ingestados
- ✅ Aparecen en el grid

### 9. Verificar Responsividad

**Pasos**:
1. Redimensionar ventana del navegador
2. Probar en diferentes tamaños:
   - Desktop (1920px)
   - Tablet (768px)
   - Mobile (375px)

**Resultado Esperado**:
- ✅ Layout se adapta correctamente
- ✅ Grid cambia de 3 columnas a 2 a 1
- ✅ Botones accesibles en todos los tamaños
- ✅ Modales se ajustan al viewport

### 10. Integración con Agente

**Pasos**:
1. Crear documento con contenido específico:
   ```markdown
   # ODCS Best Practice: Metadata Section
   
   Always include comprehensive metadata in your ODCS contracts.
   The metadata section should contain:
   - Contract ID
   - Version
   - Owner
   - Description
   ```
2. Ir a la página del Editor
3. Preguntar al agente: "¿Qué debo incluir en la sección de metadata?"

**Resultado Esperado**:
- ✅ Agente menciona el documento creado
- ✅ Respuesta incluye información del documento
- ✅ Agente cita el documento como fuente

## Testing de API Directa

### Listar Documentos
```bash
curl http://localhost:8000/api/knowledge/documents
```

**Esperado**: Array de documentos con metadata

### Obtener Estadísticas
```bash
curl http://localhost:8000/api/knowledge/status
```

**Esperado**: 
```json
{
  "total_documents": 5,
  "ingested_count": 4,
  "not_ingested_count": 1,
  "documents": [...]
}
```

### Crear Documento
```bash
curl -X POST http://localhost:8000/api/knowledge/create \
  -H "Content-Type: application/json" \
  -d '{
    "title": "API Test",
    "content": "# Test\nContent here",
    "document_type": "tutorial",
    "category": "api-tests",
    "tags": ["api", "test"],
    "format": "markdown"
  }'
```

**Esperado**: Documento creado con ID

### Eliminar Documento
```bash
curl -X DELETE http://localhost:8000/api/knowledge/api_test
```

**Esperado**: 
```json
{
  "success": true,
  "message": "Document 'api_test' deleted successfully"
}
```

## Casos de Error

### 1. Subir Archivo Sin Título
**Pasos**: Intentar subir sin completar título  
**Esperado**: Botón "Upload" deshabilitado

### 2. Crear Documento Sin Contenido
**Pasos**: Intentar crear sin contenido  
**Esperado**: Botón "Create Document" deshabilitado

### 3. Archivo No Soportado
**Pasos**: Intentar subir `.pdf` o `.docx`  
**Esperado**: Input solo acepta `.md`, `.json`, `.txt`

### 4. Documento No Existe
**Pasos**: Intentar ingestar documento eliminado  
**Esperado**: Error 404 con mensaje claro

### 5. Servicio No Disponible
**Pasos**: Detener Python Bridge, intentar operación  
**Esperado**: Error de conexión con mensaje claro

## Checklist de Validación

### Funcionalidad
- [ ] Subir archivo .md
- [ ] Subir archivo .json
- [ ] Subir archivo .txt
- [ ] Crear documento inline
- [ ] Listar documentos
- [ ] Ver estadísticas
- [ ] Ingestar documento
- [ ] Eliminar documento
- [ ] Refrescar lista
- [ ] Configurar storage path

### UI/UX
- [ ] Indicadores de estado visibles
- [ ] Botones funcionan correctamente
- [ ] Modales abren/cierran correctamente
- [ ] Formularios validan correctamente
- [ ] Mensajes de error claros
- [ ] Loading states visibles
- [ ] Responsive en mobile
- [ ] Responsive en tablet
- [ ] Responsive en desktop

### Integración
- [ ] Documentos aparecen en RAG
- [ ] Agente puede usar documentos
- [ ] Metadata se preserva
- [ ] Archivos se guardan correctamente
- [ ] Eliminación limpia archivos

### Performance
- [ ] Carga rápida de página
- [ ] Subida de archivos rápida
- [ ] Refresh instantáneo
- [ ] Sin memory leaks
- [ ] Sin errores en consola

## Problemas Conocidos

### No Críticos
1. **Warnings de Python linting** - No afectan funcionalidad
2. **Cambio de storage path requiere reinicio** - Documentado

### A Monitorear
1. **Archivos grandes (>10MB)** - Puede necesitar streaming
2. **Ingesta concurrente** - Puede necesitar cola
3. **Muchos documentos (>1000)** - Puede necesitar paginación

## Reporte de Bugs

Si encuentras un bug, documentar:
1. **Pasos para reproducir**
2. **Resultado esperado**
3. **Resultado actual**
4. **Screenshots** (si aplica)
5. **Logs de consola** (F12 en navegador)
6. **Logs de Python Bridge** (terminal)

## Conclusión

Esta guía cubre todos los escenarios principales de testing. Completar todos los checks asegura que la funcionalidad está lista para producción.

**Tiempo estimado de testing**: 30-45 minutos

---

**Última actualización**: 30 de enero de 2026
