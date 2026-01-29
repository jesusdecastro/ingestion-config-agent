# React IDE Quick Start Guide

Get the ODCS React IDE running in 5 minutes.

## Prerequisites

- Node.js 20+ and pnpm 8+
- Python 3.11+ with uv or pip
- AWS CLI configured with SSO

## Installation

### 1. Install Dependencies

```powershell
# Install Node.js dependencies
pnpm install

# Install Python dependencies (if not done)
.\make.ps1 install
```

### 2. Configure Environment

```powershell
# Copy environment files
Copy-Item apps/api/.env.example apps/api/.env
Copy-Item apps/web/.env.example apps/web/.env
```

### 3. Configure AWS (if needed)

```powershell
# Login to AWS SSO
.\make.ps1 aws-login

# Verify credentials
aws sts get-caller-identity
```

## Running the IDE

### Option 1: One Command (Recommended)

```powershell
.\start-react-ide.ps1
```

This starts all three services:
- Python Agent Bridge (port 8000)
- Node.js API (port 3000)
- React Frontend (port 5173)

### Option 2: Individual Services

```powershell
# Terminal 1: Python Agent
python apps/api/python_bridge.py

# Terminal 2: Node.js API
pnpm --filter api dev

# Terminal 3: React Frontend
pnpm --filter web dev
```

## Access the IDE

Open your browser to: **http://localhost:5173**

## First Steps

### 1. Open the Editor

Click "Editor" in the navigation or go to http://localhost:5173/editor

### 2. Choose Format

Select JSON or YAML from the dropdown in the top-right

### 3. Start Editing

The Monaco editor will load with a basic template. Start typing!

### 4. Ask the AI

In the chat panel on the right, try:
- "Create a basic DataContract for customer data"
- "Add a field for email address"
- "Validate this contract"

### 5. Review Proposals

When the AI suggests changes:
1. Review the proposal in the banner at the top
2. Click "✅ Accept Changes" to apply
3. Or click "❌ Reject" to dismiss

## Troubleshooting

### Python Agent Not Starting

```powershell
# Check if port 8000 is in use
netstat -ano | findstr :8000

# Kill process if needed
taskkill /PID <pid> /F

# Restart
python apps/api/python_bridge.py
```

### Node.js API Errors

```powershell
# Check if port 3000 is in use
netstat -ano | findstr :3000

# Reinstall dependencies
pnpm install --force

# Restart
pnpm --filter api dev
```

### Frontend Not Loading

```powershell
# Clear cache and restart
Remove-Item -Recurse -Force apps/web/node_modules/.vite
pnpm --filter web dev
```

### AWS Bedrock Errors

```powershell
# Check credentials
aws sts get-caller-identity

# Re-login
.\make.ps1 aws-login

# Check region
$env:AWS_REGION
```

## Common Issues

### "WebSocket connection failed"

- Ensure Node.js API is running on port 3000
- Check browser console for errors
- Verify CORS settings in `apps/api/.env`

### "Python agent not responding"

- Check if Python bridge is running: `curl http://localhost:8000/health`
- Verify AWS credentials are configured
- Check Python logs for errors

### "Module not found" errors

```powershell
# Reinstall all dependencies
pnpm clean
pnpm install
```

## Next Steps

- Read the [React Implementation Guide](../development/react-implementation-complete.md)
- Explore the [Architecture Documentation](../design/react-migration-plan.md)
- Check the [API Documentation](../api/endpoints.md) (TODO)

## Support

For issues, check:
1. Browser console (F12)
2. Node.js API logs
3. Python agent logs
4. GitHub issues

---

**Happy coding!** 🚀
