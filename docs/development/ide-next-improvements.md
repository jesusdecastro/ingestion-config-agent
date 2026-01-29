# IDE Next Improvements - Roadmap

## Estado Actual ✅

El IDE está completamente funcional con:
- Layout compacto profesional
- Selectores CSS correctos (Streamlit 1.28+)
- Branding Santander aplicado
- Diseño responsive
- Chat integrado con agente AI

## Mejoras Prioritarias

### 1. Optimización de Performance 🚀

#### A. Lazy Loading de Componentes
**Problema**: Todos los componentes se cargan al inicio
**Solución**: Cargar componentes bajo demanda

```python
# Implementar en ide.py
@st.cache_resource
def load_agent_lazy():
    """Cargar agente solo cuando se necesite."""
    return initialize_agent()

# Cargar solo cuando el usuario interactúa
if st.session_state.get("chat_active"):
    agent = load_agent_lazy()
```

**Impacto**: Reducir tiempo de carga inicial en 40-60%

#### B. Caché de Sesiones
**Problema**: Las sesiones se recargan en cada rerun
**Solución**: Cachear lista de sesiones

```python
@st.cache_data(ttl=60)  # Cache por 60 segundos
def load_sessions_cached(workspace_path: str):
    """Cargar sesiones con caché."""
    return _load_all_sessions(Path(workspace_path))
```

**Impacto**: Mejorar responsividad del selector de sesiones

#### C. Optimización de CSS
**Problema**: CSS se inyecta en cada rerun
**Solución**: Mover CSS a archivo estático

```python
# Crear: src/odcs_agent/interface/static/styles.css
# Cargar una sola vez al inicio
```

**Impacto**: Reducir overhead de rendering

### 2. Mejoras de UX 🎨

#### A. Atajos de Teclado
**Funcionalidad**: Atajos para acciones comunes

```python
# Implementar en ide.py
KEYBOARD_SHORTCUTS = {
    "Ctrl+S": "save_session",
    "Ctrl+V": "validate_contract",
    "Ctrl+E": "export_contract",
    "Ctrl+/": "toggle_chat",
    "Ctrl+K": "focus_chat_input",
}
```

**Atajos Propuestos**:
- `Ctrl+S`: Guardar sesión
- `Ctrl+V`: Validar contrato
- `Ctrl+E`: Exportar
- `Ctrl+/`: Toggle chat
- `Ctrl+K`: Focus en chat input
- `Esc`: Cerrar modales

#### B. Indicador de Guardado Automático
**Funcionalidad**: Mostrar estado de guardado en tiempo real

```python
# En header
if session_data.get("auto_save_enabled"):
    if session_data.get("saving"):
        st.markdown("💾 Guardando...")
    elif session_data.get("last_auto_save"):
        st.markdown(f"✓ Guardado {time_ago(last_auto_save)}")
```

#### C. Historial de Cambios (Undo/Redo)
**Funcionalidad**: Permitir deshacer/rehacer cambios

```python
# Implementar stack de cambios
if "change_history" not in st.session_state:
    st.session_state.change_history = []
    st.session_state.history_index = -1

def save_to_history(content):
    """Guardar estado en historial."""
    st.session_state.change_history.append(content)
    st.session_state.history_index += 1

def undo():
    """Deshacer último cambio."""
    if st.session_state.history_index > 0:
        st.session_state.history_index -= 1
        return st.session_state.change_history[st.session_state.history_index]
```

#### D. Búsqueda en Editor
**Funcionalidad**: Find/Replace en el editor

```python
# Agregar barra de búsqueda sobre editor
with st.expander("🔍 Buscar en editor", expanded=False):
    search_term = st.text_input("Buscar", key="editor_search")
    replace_term = st.text_input("Reemplazar con", key="editor_replace")
    
    col1, col2 = st.columns(2)
    with col1:
        if st.button("Buscar siguiente"):
            # Implementar búsqueda
            pass
    with col2:
        if st.button("Reemplazar todo"):
            # Implementar reemplazo
            pass
```

### 3. Funcionalidades Avanzadas 💡

#### A. Vista Split (YAML/JSON)
**Funcionalidad**: Ver YAML y JSON lado a lado

```python
# Toggle para vista split
view_mode = st.radio(
    "Vista",
    options=["Editor", "Split YAML/JSON", "Preview"],
    horizontal=True,
    label_visibility="collapsed"
)

if view_mode == "Split YAML/JSON":
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("**YAML**")
        yaml_content = st.text_area(...)
    with col2:
        st.markdown("**JSON**")
        json_content = convert_to_json(yaml_content)
        st.code(json_content, language="json")
```

#### B. Diff Visual para Cambios Pendientes
**Funcionalidad**: Mostrar diferencias de forma visual

```python
# Usar difflib para mostrar cambios
import difflib

def render_diff(original, modified):
    """Renderizar diff visual."""
    diff = difflib.unified_diff(
        original.splitlines(),
        modified.splitlines(),
        lineterm=""
    )
    
    for line in diff:
        if line.startswith('+'):
            st.markdown(f'<span style="background: #d4edda;">{line}</span>', 
                       unsafe_allow_html=True)
        elif line.startswith('-'):
            st.markdown(f'<span style="background: #f8d7da;">{line}</span>', 
                       unsafe_allow_html=True)
```

#### C. Snippets y Autocompletado
**Funcionalidad**: Snippets comunes de ODCS

```python
# Sidebar con snippets
with st.sidebar:
    st.markdown("### Snippets")
    
    snippets = {
        "Metadata básico": """metadata:
  id: my-contract
  version: 1.0.0
  owner: team-name""",
        "Source S3": """source:
  type: s3
  bucket: my-bucket
  path: /data/""",
        "Quality Rule": """quality:
  - name: not_null
    field: id
    threshold: 100"""
    }
    
    for name, code in snippets.items():
        if st.button(name, use_container_width=True):
            # Insertar snippet en cursor
            st.session_state.insert_snippet = code
```

#### D. Validación en Tiempo Real
**Funcionalidad**: Validar mientras se escribe

```python
# Debounced validation
import time

if "last_validation" not in st.session_state:
    st.session_state.last_validation = 0

current_time = time.time()
if current_time - st.session_state.last_validation > 2:  # 2 segundos
    # Validar automáticamente
    errors, warnings = validate_contract(content)
    st.session_state.last_validation = current_time
    
    # Mostrar errores inline
    if errors:
        st.error(f"{len(errors)} errores encontrados")
```

### 4. Mejoras de Chat 💬

#### A. Sugerencias Contextuales
**Funcionalidad**: Sugerir preguntas basadas en contexto

```python
# Analizar contenido del editor
def get_contextual_suggestions(content):
    """Generar sugerencias basadas en contenido."""
    suggestions = []
    
    if not content:
        suggestions.append("¿Cómo empiezo un contrato ODCS?")
    elif "source" not in content:
        suggestions.append("Agregar configuración de source")
    elif "quality" not in content:
        suggestions.append("Agregar reglas de calidad")
    
    return suggestions

# Mostrar sugerencias
suggestions = get_contextual_suggestions(session_data.get("content", ""))
if suggestions:
    st.markdown("**Sugerencias:**")
    for suggestion in suggestions:
        if st.button(f"💡 {suggestion}", key=f"suggest_{suggestion}"):
            # Enviar sugerencia al chat
            st.session_state.pending_message = suggestion
```

#### B. Historial de Chat Persistente
**Funcionalidad**: Guardar historial de chat con la sesión

```python
# Guardar chat en session_data
def save_session_with_chat(session_data):
    """Guardar sesión incluyendo historial de chat."""
    session_file = get_session_file(session_data["id"])
    
    data = {
        **session_data,
        "chat_history": st.session_state.get("chat_history", [])
    }
    
    with open(session_file, "w") as f:
        json.dump(data, f, indent=2)
```

#### C. Exportar Conversación
**Funcionalidad**: Exportar chat como markdown

```python
def export_chat_history(chat_history):
    """Exportar chat como markdown."""
    md_content = "# Chat History\n\n"
    
    for msg in chat_history:
        role = "Usuario" if msg["role"] == "user" else "Asistente"
        timestamp = msg.get("timestamp", "")
        content = msg.get("content", "")
        
        md_content += f"## {role} ({timestamp})\n\n{content}\n\n---\n\n"
    
    return md_content

# Botón de exportar
if st.button("Exportar chat"):
    md = export_chat_history(session_data.get("chat_history", []))
    st.download_button(
        "Descargar chat.md",
        md,
        file_name="chat_history.md",
        mime="text/markdown"
    )
```

### 5. Mejoras de Validación ✓

#### A. Validación Incremental
**Funcionalidad**: Validar solo secciones modificadas

```python
def validate_incremental(old_content, new_content):
    """Validar solo cambios."""
    old_data = yaml.safe_load(old_content)
    new_data = yaml.safe_load(new_content)
    
    # Detectar secciones modificadas
    modified_sections = []
    for key in new_data:
        if old_data.get(key) != new_data.get(key):
            modified_sections.append(key)
    
    # Validar solo secciones modificadas
    errors = []
    for section in modified_sections:
        section_errors = validate_section(section, new_data[section])
        errors.extend(section_errors)
    
    return errors
```

#### B. Sugerencias de Corrección
**Funcionalidad**: Sugerir cómo corregir errores

```python
def get_fix_suggestions(error):
    """Obtener sugerencias de corrección."""
    suggestions = {
        "missing_field": "Agregar campo requerido: {field}",
        "invalid_type": "Cambiar tipo de {field} a {expected_type}",
        "invalid_format": "Formato correcto: {example}",
    }
    
    error_type = error.get("type")
    return suggestions.get(error_type, "").format(**error)

# Mostrar con botón de auto-fix
for error in errors:
    st.error(error["message"])
    suggestion = get_fix_suggestions(error)
    if suggestion:
        if st.button(f"🔧 {suggestion}", key=f"fix_{error['field']}"):
            # Aplicar corrección automática
            apply_fix(error)
```

### 6. Mejoras de Exportación 📤

#### A. Múltiples Formatos de Exportación
**Funcionalidad**: Exportar en diferentes formatos

```python
export_format = st.selectbox(
    "Formato de exportación",
    options=["YAML", "JSON", "TOML", "Python Dict", "Terraform"]
)

if export_format == "Terraform":
    # Convertir a formato Terraform
    tf_content = convert_to_terraform(contract_data)
    st.code(tf_content, language="hcl")
```

#### B. Exportar con Documentación
**Funcionalidad**: Generar README junto con el contrato

```python
def generate_documentation(contract_data):
    """Generar documentación del contrato."""
    doc = f"""# DataContract: {contract_data['metadata']['id']}

## Metadata
- Version: {contract_data['metadata']['version']}
- Owner: {contract_data['metadata']['owner']}

## Source
{describe_source(contract_data.get('source', {}))}

## Target
{describe_target(contract_data.get('target', {}))}

## Quality Rules
{describe_quality_rules(contract_data.get('quality', []))}
"""
    return doc

# Exportar con docs
if st.button("Exportar con documentación"):
    contract_file = export_contract(session_data)
    docs_file = generate_documentation(contract_data)
    
    # Crear ZIP con ambos archivos
    create_export_zip([contract_file, docs_file])
```

### 7. Mejoras de Sesiones 📁

#### A. Tags y Categorías
**Funcionalidad**: Organizar sesiones con tags

```python
# En session_selector.py
tags = st.multiselect(
    "Filtrar por tags",
    options=get_all_tags(),
    key="session_tags_filter"
)

# Filtrar sesiones por tags
if tags:
    sessions = [s for s in sessions if any(t in s.get("tags", []) for t in tags)]
```

#### B. Duplicar Sesión
**Funcionalidad**: Crear copia de sesión existente

```python
# En session_selector.py
if st.button("Duplicar", key=f"duplicate_{session['id']}"):
    new_session = duplicate_session(session)
    st.success(f"Sesión duplicada: {new_session['name']}")
    st.rerun()
```

#### C. Plantillas Personalizadas
**Funcionalidad**: Guardar sesión como plantilla

```python
# En IDE
if st.button("Guardar como plantilla"):
    template_name = st.text_input("Nombre de plantilla")
    template_category = st.selectbox("Categoría", ["custom", "team", "personal"])
    
    if st.button("Crear plantilla"):
        save_as_template(session_data, template_name, template_category)
        st.success("Plantilla creada!")
```

## Priorización de Implementación

### Sprint 1 (Alta Prioridad) 🔥
1. **Atajos de teclado** - Mejora significativa de UX
2. **Guardado automático** - Prevenir pérdida de datos
3. **Validación en tiempo real** - Feedback inmediato
4. **Caché de sesiones** - Mejor performance

### Sprint 2 (Media Prioridad) ⚡
1. **Vista Split YAML/JSON** - Funcionalidad útil
2. **Snippets** - Acelerar desarrollo
3. **Diff visual** - Mejor revisión de cambios
4. **Sugerencias contextuales** - Mejor experiencia de chat

### Sprint 3 (Baja Prioridad) 💡
1. **Historial de cambios (Undo/Redo)** - Nice to have
2. **Búsqueda en editor** - Funcionalidad avanzada
3. **Exportar con documentación** - Valor agregado
4. **Tags y categorías** - Mejor organización

## Métricas de Éxito

### Performance
- Tiempo de carga inicial < 2 segundos
- Tiempo de respuesta de validación < 500ms
- Tiempo de guardado < 200ms

### UX
- Reducción de clics para tareas comunes en 50%
- Aumento de uso de atajos de teclado > 30%
- Satisfacción de usuario > 4.5/5

### Funcionalidad
- Tasa de error de validación < 5%
- Uso de snippets > 40% de usuarios
- Exportaciones exitosas > 95%

## Notas de Implementación

### Consideraciones Técnicas
1. **Streamlit Limitations**: Algunas funcionalidades (atajos de teclado) requieren JavaScript custom
2. **State Management**: Usar `st.session_state` cuidadosamente para evitar memory leaks
3. **Performance**: Implementar lazy loading y caché agresivo
4. **Testing**: Agregar tests para cada nueva funcionalidad

### Dependencias Adicionales
```toml
# Agregar a pyproject.toml
[project.optional-dependencies]
advanced = [
    "streamlit-ace>=0.1.1",  # Editor avanzado
    "streamlit-shortcuts>=0.1.0",  # Atajos de teclado
    "python-diff-match-patch>=1.0.0",  # Diff visual
]
```

## Referencias

- **Streamlit Components**: https://streamlit.io/components
- **Keyboard Shortcuts**: https://github.com/streamlit/streamlit/issues/298
- **Code Editor**: https://github.com/okld/streamlit-ace
- **Diff Library**: https://github.com/google/diff-match-patch

---

**Última actualización**: 2026-01-28
**Próxima revisión**: Después de Sprint 1
