# Python Bridge Endpoint Fix - 2026-02-02

## Issue

The Node.js API was receiving 404 errors when trying to communicate with the Python bridge:

```
Python bridge validate error: AxiosError: Request failed with status code 404
Python bridge chat error: AxiosError: Request failed with status code 404
```

## Root Cause

**Endpoint path mismatch** between Node.js API and Python bridge:

- **Node.js API** (pythonBridge.ts) was calling:
  - `POST /agent/chat`
  - `POST /agent/validate`

- **Python bridge** (python_bridge.py) had endpoints at:
  - `POST /api/chat`
  - `POST /api/validate`

## Solution

Updated Python bridge endpoint paths to match Node.js API expectations:

```python
# Before
@app.post("/api/chat", response_model=ChatResponse)
@app.post("/api/validate", response_model=ValidateResponse)

# After
@app.post("/agent/chat", response_model=ChatResponse)
@app.post("/agent/validate", response_model=ValidateResponse)
```

## Files Modified

- `apps/api/python_bridge.py` - Updated 2 endpoint paths

## Verification

The Python bridge now exposes the correct endpoints:
- `POST /agent/chat` - Chat with ODCS agent
- `POST /agent/validate` - Validate ODCS contracts
- `GET /health` - Health check (unchanged)
- All other endpoints remain at `/api/*` paths

## Testing

After restart, the Node.js API should successfully communicate with the Python bridge:

1. Chat requests will be routed to `/agent/chat`
2. Validation requests will be routed to `/agent/validate`
3. No more 404 errors in the logs

## Next Steps

- Restart the Python bridge: `.\make.ps1 python-bridge`
- Restart the full stack: `.\make.ps1 web-full`
- Test chat and validation functionality in the UI
