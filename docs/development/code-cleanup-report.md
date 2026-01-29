# Code Cleanup Report

**Date**: 2026-01-29  
**Scope**: React Web App, Node.js API, Python Backend

## Executive Summary

Auditoría completa del código para identificar archivos redundantes, rotos o innecesarios. Se encontraron **7 elementos** que requieren acción.

## 🔴 Archivos para ELIMINAR

### 1. `apps/api/src/routes/contracts.ts`

**Razón**: Código stub no utilizado, nunca registrado en app.ts

**Evidencia**:
- Todos los métodos tienen `// TODO: Fetch from storage`
- No está registrado en `apps/api/src/app.ts`
- No hay referencias en el código

**Acción**: Eliminar archivo completo

---

### 2. `apps/api/src/routes/health.ts`

**Razón**: Duplicado - health check ya existe en `app.ts`

**Evidencia**:
```typescript
// En app.ts (línea 24)
app.get('/health', async () => ({ status: 'ok' }));

// En health.ts - mismo endpoint duplicado
app.get('/health', async () => { ... });
```

**Acción**: Eliminar archivo completo (el de app.ts es suficiente)

---

### 3. `src/odcs_agent/agent/tools.py`

**Razón**: Clase legacy no utilizada - funcionalidad movida a `odcs_agent.py`

**Evidencia**:
- Solo usado en tests antiguos y ejemplos
- Toda la funcionalidad está ahora en `ODCSAgent` como métodos `@tool`
- Duplica código innecesariamente

**Acción**: 
1. Eliminar archivo
2. Actualizar tests para usar `ODCSAgent` directamente
3. Actualizar ejemplos en `examples/`

---

### 4. `src/odcs_agent/agent/README.md`

**Razón**: Documentación en ubicación incorrecta (debe estar en `docs/`)

**Evidencia**:
- Viola regla de docs-organization.md
- Contenido desactualizado (referencias a código viejo)

**Acción**:
1. Mover contenido útil a `docs/guides/agent-usage.md`
2. Eliminar README.md del código fuente

---

### 5. `README-REACT.md` (root)

**Razón**: Documentación duplicada y desactualizada

**Evidencia**:
- Información ya está en README.md principal
- Comandos desactualizados (usa `pnpm` directo en lugar de `make.ps1`)
- Confunde a usuarios

**Acción**: Eliminar (README.md principal es suficiente)

---

## ⚠️ Archivos para REVISAR (Decisión del usuario)

### 6. `web/` folder (root)

**Ubicación**: `/web/` (raíz del proyecto)

**Contenido**:
```
web/
├── package.json
├── tailwind.config.js
└── vite.config.js
```

**Pregunta**: ¿Es esto un intento fallido de setup? ¿O es necesario?

**Evidencia**:
- Parece duplicado de `apps/web/`
- No está referenciado en ningún script
- Puede ser residuo de refactoring

**Recomendación**: Probablemente eliminar, pero confirmar primero

---

### 7. `apps/api/__pycache__/` 

**Razón**: Archivos compilados de Python en directorio Node.js

**Evidencia**:
- `__pycache__` no debería estar en `apps/api/`
- Probablemente de `python_bridge.py`

**Acción**: 
1. Agregar a `.gitignore`
2. Eliminar del repositorio

---

## ✅ Código LIMPIO (No requiere acción)

### React Web App (`apps/web/`)

**Estado**: ✅ Bien estructurado

```
apps/web/src/
├── components/     # 5 componentes activos
├── hooks/          # Custom hooks
├── lib/            # Utilidades
├── pages/          # 3 páginas (Welcome, Editor, Templates)
├── stores/         # Zustand state management
└── styles/         # CSS global
```

**Observaciones**:
- Estructura clara y modular
- Sin código duplicado
- Todos los componentes están en uso

---

### Node.js API (`apps/api/`)

**Estado**: ✅ Mayormente limpio (después de eliminar contracts.ts y health.ts)

```
apps/api/src/
├── routes/
│   ├── agent.ts       # ✅ En uso
│   └── templates.ts   # ✅ En uso
├── services/
│   └── pythonBridge.ts # ✅ En uso
├── app.ts             # ✅ Main app
└── server.ts          # ✅ Entry point
```

---

### Python Backend (`src/odcs_agent/`)

**Estado**: ✅ Bien organizado (después de eliminar tools.py)

```
src/odcs_agent/
├── agent/          # ✅ Strands agent implementation
├── interface/      # ✅ Streamlit UI (legacy pero funcional)
├── models/         # ✅ Pydantic models
├── rag/            # ✅ RAG system
├── storage/        # ✅ Storage abstraction
└── templates/      # ✅ Template management
```

**Observaciones**:
- `interface/` es legacy (Streamlit) pero aún funcional
- Mantener hasta que React IDE esté completo
- Todo el código está en uso

---

## 📋 Plan de Acción

### Fase 1: Eliminaciones Seguras (Hacer ahora)

```powershell
# 1. Eliminar archivos no utilizados
Remove-Item apps/api/src/routes/contracts.ts
Remove-Item apps/api/src/routes/health.ts
Remove-Item README-REACT.md

# 2. Limpiar __pycache__
Remove-Item -Recurse apps/api/__pycache__

# 3. Actualizar .gitignore
Add-Content .gitignore "`napps/api/__pycache__/"
```

### Fase 2: Refactoring de tools.py (Requiere tests)

1. **Actualizar tests** que usan `ODCSTools`:
   - `tests/unit/test_agent.py`
   - `tests/integration/test_agent_ide_integration.py`
   
2. **Actualizar ejemplos**:
   - `examples/agent_demo.py`
   - `examples/error_handling_demo.py`

3. **Eliminar** `src/odcs_agent/agent/tools.py`

### Fase 3: Reorganizar Documentación

1. **Mover** contenido útil de `src/odcs_agent/agent/README.md` a `docs/guides/`
2. **Eliminar** README.md del código fuente
3. **Actualizar** referencias en documentación

### Fase 4: Decisión sobre `/web/` folder

**Pregunta para el usuario**: ¿Eliminar `/web/` folder en la raíz?

---

## 🎯 Impacto Esperado

### Antes de Limpieza

- **Archivos redundantes**: 7
- **Código duplicado**: ~500 líneas
- **Confusión potencial**: Alta (múltiples READMEs, rutas no usadas)

### Después de Limpieza

- **Archivos redundantes**: 0
- **Código duplicado**: 0
- **Confusión potencial**: Baja
- **Mantenibilidad**: Mejorada

---

## 📊 Resumen por Categoría

| Categoría | Archivos | Acción |
|-----------|----------|--------|
| **Eliminar inmediatamente** | 5 | contracts.ts, health.ts, tools.py, agent/README.md, README-REACT.md |
| **Revisar con usuario** | 2 | /web/ folder, __pycache__ |
| **Mantener** | Todo lo demás | Código activo y necesario |

---

## ✅ Checklist de Limpieza

### Inmediato
- [ ] Eliminar `apps/api/src/routes/contracts.ts`
- [ ] Eliminar `apps/api/src/routes/health.ts`
- [ ] Eliminar `README-REACT.md`
- [ ] Limpiar `apps/api/__pycache__/`
- [ ] Actualizar `.gitignore`

### Requiere Tests
- [ ] Actualizar tests que usan `ODCSTools`
- [ ] Actualizar ejemplos
- [ ] Eliminar `src/odcs_agent/agent/tools.py`

### Documentación
- [ ] Mover contenido de `agent/README.md` a `docs/guides/`
- [ ] Eliminar `src/odcs_agent/agent/README.md`

### Decisión Usuario
- [ ] Confirmar eliminación de `/web/` folder
- [ ] Ejecutar limpieza final

---

## 🚀 Próximos Pasos

1. **Revisar este reporte** con el equipo
2. **Decidir sobre `/web/` folder**
3. **Ejecutar Fase 1** (eliminaciones seguras)
4. **Ejecutar Fase 2** (refactoring con tests)
5. **Ejecutar Fase 3** (reorganizar docs)
6. **Verificar** que todo funciona correctamente

---

## 📝 Notas Adicionales

### Código Legacy pero Funcional

**Streamlit Interface** (`src/odcs_agent/interface/`):
- Es legacy pero aún funciona
- Mantener hasta que React IDE esté 100% completo
- No eliminar todavía

### Archivos de Configuración

Todos los archivos de configuración están correctos:
- `.eslintrc.cjs` ✅
- `tsconfig.json` ✅
- `vite.config.ts` ✅
- `tailwind.config.js` ✅
- `postcss.config.js` ✅

No requieren limpieza.
