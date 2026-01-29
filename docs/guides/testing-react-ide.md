# Testing the React IDE - Step by Step

**Status**: Ready for testing  
**Date**: January 29, 2026

## Prerequisites Check

Before starting, verify you have:

```powershell
# Check Node.js version (need 20+)
node --version

# Check pnpm (need 8+)
pnpm --version

# Check Python (need 3.11+)
python --version

# Check AWS CLI
aws --version
```

If any are missing, install them first.

## Step 1: Install Dependencies

```powershell
# Install Node.js dependencies
pnpm install

# This should complete without errors
# Expected time: 1-2 minutes
```

## Step 2: Setup Environment

```powershell
# Copy environment files
Copy-Item apps/api/.env.example apps/api/.env
Copy-Item apps/web/.env.example apps/web/.env

# Verify files were created
Test-Path apps/api/.env
Test-Path apps/web/.env
# Both should return: True
```

## Step 3: Configure AWS (if needed)

```powershell
# Check if AWS is configured
aws sts get-caller-identity

# If error, login to AWS SSO
.\make.ps1 aws-login
```

## Step 4: Start the IDE

### Option A: All at once (Recommended)

```powershell
.\start-react-ide.ps1
```

You should see:
```
=== Checking Prerequisites ===
✓ pnpm found
✓ Python found

=== Installing Dependencies ===
✓ Node.js dependencies already installed

=== Setting up Environment ===
✓ Environment configured

=== Starting Services ===
ℹ Starting Python Agent Bridge on http://localhost:8000
ℹ Starting Node.js API on http://localhost:3000
ℹ Starting React Frontend on http://localhost:5173
```

### Option B: Individual terminals

**Terminal 1: Python Agent**
```powershell
python apps/api/python_bridge.py
```
Wait for: `INFO:     Uvicorn running on http://0.0.0.0:8000`

**Terminal 2: Node.js API**
```powershell
pnpm --filter api dev
```
Wait for: `🚀 Server running at http://0.0.0.0:3000`

**Terminal 3: React Frontend**
```powershell
pnpm --filter web dev
```
Wait for: `Local: http://localhost:5173/`

## Step 5: Verify Services

Open new terminal and check health endpoints:

```powershell
# Python Agent
curl http://localhost:8000/health
# Expected: {"status":"ok"}

# Node.js API
curl http://localhost:3000/health
# Expected: {"status":"ok"}

# React Frontend
curl http://localhost:5173
# Expected: HTML content
```

## Step 6: Open the IDE

Open your browser to: **http://localhost:5173**

You should see:
- Welcome page or navigation
- Clean, modern interface
- No console errors (press F12 to check)

## Step 7: Test Basic Functionality

### 7.1 Navigate to Editor

Click "Editor" in navigation or go to: http://localhost:5173/editor

**Expected**:
- Monaco editor loads
- Format selector shows (JSON/YAML)
- Chat panel on the right
- Approval banner at top (placeholder state)

### 7.2 Test Editor

1. Type in the editor:
```json
{
  "test": "hello"
}
```

2. Change format to YAML
3. Editor should update syntax highlighting

**Expected**:
- Typing works smoothly
- Syntax highlighting appears
- Format switch works
- No lag or errors

### 7.3 Test Chat Connection

Look at chat panel, top-right corner.

**Expected**:
- Green dot = Connected
- Red dot = Disconnected

If red:
- Check Node.js API is running
- Check browser console for errors
- Verify WebSocket URL in .env

### 7.4 Test AI Chat

In chat panel, type:
```
Create a basic DataContract
```

Press Send.

**Expected**:
1. Message appears on right (blue bubble)
2. "Processing..." appears briefly
3. Agent response streams in (gray bubble)
4. Response completes

**If nothing happens**:
- Check Python agent is running
- Check AWS credentials
- Look at Python agent logs
- Check Node.js API logs

### 7.5 Test Approval System

Ask the agent:
```
Add a customer_id field to the contract
```

**Expected**:
1. Agent responds with suggestion
2. Approval banner turns RED
3. Shows "📝 Agent Proposal Ready"
4. Two buttons: "✅ Accept Changes" and "❌ Reject"
5. Can expand "▼ 📄 Preview Content"

Click "✅ Accept Changes":
- Editor content updates
- Banner returns to gray placeholder
- Success message appears

Click "❌ Reject":
- Editor unchanged
- Banner returns to placeholder

## Step 8: Test Error Handling

### 8.1 Stop Python Agent

Stop the Python agent (Ctrl+C in its terminal).

In chat, send a message.

**Expected**:
- Error message appears
- User is informed of the issue
- App doesn't crash

Restart Python agent:
```powershell
python apps/api/python_bridge.py
```

### 8.2 Stop Node.js API

Stop Node.js API (Ctrl+C).

**Expected**:
- WebSocket indicator turns red
- Chat shows "Disconnected"
- Auto-reconnect attempts after 3 seconds

Restart API:
```powershell
pnpm --filter api dev
```

**Expected**:
- Indicator turns green
- Chat reconnects automatically

## Common Issues and Solutions

### Issue: "pnpm: command not found"

```powershell
npm install -g pnpm
```

### Issue: "Port 3000 already in use"

```powershell
# Find process using port 3000
netstat -ano | findstr :3000

# Kill it (replace <PID> with actual PID)
taskkill /PID <PID> /F
```

### Issue: "Python agent not responding"

```powershell
# Check if it's running
curl http://localhost:8000/health

# Check AWS credentials
aws sts get-caller-identity

# Check Python logs for errors
```

### Issue: "WebSocket connection failed"

1. Check Node.js API is running
2. Check browser console (F12)
3. Verify CORS settings in `apps/api/.env`
4. Try hard refresh (Ctrl+Shift+R)

### Issue: "Monaco editor not loading"

1. Clear browser cache
2. Hard refresh (Ctrl+Shift+R)
3. Check browser console for errors
4. Try different browser

### Issue: "Module not found" errors

```powershell
# Clean and reinstall
pnpm clean
pnpm install
```

## Success Criteria

✅ All three services start without errors  
✅ Frontend loads at http://localhost:5173  
✅ Monaco editor displays and accepts input  
✅ WebSocket connects (green indicator)  
✅ Can send messages to agent  
✅ Agent responses appear  
✅ Approval banner shows proposals  
✅ Accept/Reject buttons work  
✅ Editor updates on accept  

## Performance Benchmarks

Expected performance:
- Initial load: < 3s
- Editor load: < 1s
- WebSocket connect: < 500ms
- Agent response: 2-5s (depends on Bedrock)
- UI interactions: < 100ms

## Next Steps After Testing

If everything works:
1. ✅ Mark MVP as complete
2. 📝 Document any issues found
3. 🚀 Plan next features
4. 📊 Gather user feedback

If issues found:
1. 📝 Document the issue
2. 🔍 Check logs (browser console, API logs, Python logs)
3. 🐛 Debug and fix
4. ✅ Re-test

## Logs Location

- **Browser Console**: F12 → Console tab
- **Node.js API**: Terminal output
- **Python Agent**: Terminal output
- **Network**: F12 → Network tab (for API calls)

## Getting Help

If stuck:
1. Check browser console (F12)
2. Check API logs
3. Check Python agent logs
4. Review documentation in `docs/`
5. Check `docs/guides/react-ide-quickstart.md`

---

**Happy Testing!** 🚀

Report any issues or feedback for continuous improvement.
