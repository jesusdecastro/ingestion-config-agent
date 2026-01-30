# Server Startup Fixes - 2026-01-30

## Summary

Fixed critical import errors and configuration issues preventing the full-stack application from starting. The server now launches successfully with all three services (Python bridge, Node.js API, React frontend) running in separate terminal windows.

## Issues Fixed

### 1. Relative Import Errors

**Problem**: Python bridge failed to start due to relative imports incompatible with direct script execution.

**Files Modified**:
- `apps/api/python_bridge.py` - Changed sys.path and imports to use absolute paths
- `backend/agent/context_manager.py` - Changed `from ..models` to `from backend.models`
- `backend/agent/factory.py` - Changed all relative imports to absolute imports
- `backend/agent/odcs_agent.py` - Changed `from ..config` to `from backend.config`
- `backend/__init__.py` - Removed non-existent `get_config` import

**Solution**: Converted all relative imports (`from ..module`) to absolute imports (`from backend.module`) to support direct script execution.

### 2. Configuration Object Mismatch

**Problem**: Code referenced `config.llm.region` but `region` is in `config.aws.region`.

**Files Modified**:
- `backend/agent/factory.py` - Updated 5 references from `config.llm.region` to `config.aws.region`

**Solution**: Corrected all config attribute references to match the actual `AppConfig` structure.

### 3. Missing Config Parameter

**Problem**: `ODCSAgent.__init__()` called `get_config()` which doesn't exist.

**Files Modified**:
- `backend/agent/odcs_agent.py` - Added `config` parameter to `__init__`, defaults to `AppConfig()`
- `backend/agent/factory.py` - Updated agent instantiation to pass `config` parameter

**Solution**: Pass config explicitly through dependency injection instead of global function.

### 4. Package Manager Issues

**Problem**: Server script used `pnpm` which wasn't in PATH for spawned terminals, and `uv run` had SSL certificate issues.

**Files Modified**:
- `scripts/server.ps1` - Changed from `pnpm` to `npm`, from `uv run python` to direct venv activation

**Solution**: 
- Use `npm` instead of `pnpm` (more universally available)
- Activate `.venv` directly instead of using `uv run` to avoid corporate SSL issues

## Server Startup Process

The `.\make.ps1 server` command now:

1. **Verifies AWS credentials** - Checks STS access, auto-attempts SSO login if needed
2. **Checks prerequisites** - Validates pnpm/npm installation
3. **Launches 3 services in separate terminals**:
   - **Python Bridge** (port 8000): Activates venv, runs FastAPI bridge
   - **Node.js API** (port 3000): Runs Express API server
   - **React Frontend** (port 5173): Runs Vite dev server

## Testing

```powershell
# Start all services
.\make.ps1 server

# Services will open in 3 separate PowerShell windows
# Access the app at: http://localhost:5173
```

## Commits

1. `4008123` - fix: update Config imports to AppConfig in python_bridge and backend/__init__
2. `22ba028` - fix: convert relative imports to absolute imports for python_bridge compatibility
3. `978bf7d` - fix: correct config.aws.region references and use npm instead of pnpm in server script

## Next Steps

- Test full integration (all 3 services communicating)
- Verify agent initialization with Bedrock
- Test contract generation flow
- Document any remaining issues

## Known Issues

- Python bridge shows deprecation warning for `@app.on_event("startup")` - should migrate to lifespan handlers
- Agent initialization may still have issues with RAG/template systems (non-critical, agent works without them)
