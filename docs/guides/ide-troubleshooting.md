# ODCS IDE Troubleshooting Guide

## Quick Start

### Start the IDE
```bash
python run_ide.py
```

The IDE will open in your browser at `http://localhost:8501`

## Common Issues

### 1. AWS Credentials Expired

**Symptom**: Error message about expired token or invalid credentials

**Solution**:
```bash
aws sso login --profile tribu-aws
```

Then refresh the browser page.

**Why**: AWS SSO tokens expire after a few hours. This is normal security behavior.

### 2. Port Already in Use

**Symptom**: `Address already in use` error

**Solution**:
```bash
# Find process using port 8501
netstat -ano | findstr :8501

# Kill the process (replace PID with actual process ID)
taskkill /PID <PID> /F

# Or use a different port
streamlit run src/odcs_agent/interface/streamlit_app_ide.py --server.port 8502
```

### 3. Module Import Errors

**Symptom**: `ModuleNotFoundError` or `ImportError`

**Solution**:
```bash
# Ensure you're in the project root
cd C:\Users\jsdecastro\repos\odcs_agent

# Verify Python path
python -c "import sys; print('\n'.join(sys.path))"

# Run from project root
python run_ide.py
```

### 4. Slow Performance

**Symptom**: App takes long to respond

**Possible Causes**:
- Agent initialization on every interaction (fixed in latest version)
- Large session files
- Network latency to AWS

**Solution**:
```bash
# Clear session cache
rm -rf data/storage/sessions/*.json

# Restart the app
python run_ide.py
```

### 5. Chat Not Working

**Symptom**: Chat input doesn't respond or causes errors

**Solution**:
- Ensure you're using the latest version (form-based chat input)
- Check if AI agent initialized successfully
- Verify AWS credentials are valid

**Debug**:
```bash
# Check logs
cat logs/odcs_ide.log | tail -50

# Look for agent initialization errors
grep "ERROR" logs/odcs_ide.log
```

### 6. Template Selection Crashes

**Symptom**: Error when selecting template or clicking "Back"

**Solution**:
- Update to latest version (includes None handling fixes)
- Clear browser cache
- Restart the app

## Diagnostic Commands

### Test Configuration
```bash
python -c "from src.odcs_agent.config import get_config; c = get_config(); print(f'Model: {c.llm.model_id}'); print(f'Region: {c.llm.region}')"
```

### Test Storage
```bash
python test_ide_simple.py
```

### Full Diagnostics
```bash
python test_ide_diagnostics.py
```

### Check AWS Credentials
```bash
aws sts get-caller-identity --profile tribu-aws
```

## Log Files

### IDE Log
```bash
# View recent logs
tail -f logs/odcs_ide.log

# Search for errors
grep "ERROR" logs/odcs_ide.log

# Search for specific session
grep "session_id" logs/odcs_ide.log
```

### Streamlit Log
```bash
# Streamlit creates logs in temp directory
# Location varies by OS
# Windows: %TEMP%\streamlit\
# Linux/Mac: /tmp/streamlit/
```

## Performance Monitoring

### Check Initialization Time
```bash
# Look for initialization logs
grep "Initialization" logs/odcs_ide.log
```

### Check Agent Response Time
```bash
# Look for agent timing
grep "Agent" logs/odcs_ide.log | grep "ms"
```

## Environment Variables

### Required
```bash
# AWS credentials (via SSO)
AWS_PROFILE=tribu-aws

# Optional overrides
ODCS_LLM_MODEL_ID=anthropic.claude-4-sonnet-20250514-v1:0
AWS_REGION=eu-west-1
```

### Debug Mode
```bash
# Enable debug logging
export DEBUG=true
python run_ide.py
```

## Browser Issues

### Clear Cache
1. Open browser DevTools (F12)
2. Right-click refresh button
3. Select "Empty Cache and Hard Reload"

### Disable Extensions
Some browser extensions interfere with Streamlit. Try:
1. Open in incognito/private mode
2. Disable ad blockers
3. Disable script blockers

## Data Recovery

### Recover Lost Session
```bash
# Sessions are saved in
ls data/storage/sessions/

# View session content
cat data/storage/sessions/<session_id>.json

# View contract content
cat data/storage/sessions/<session_id>.yaml
```

### Backup Sessions
```bash
# Create backup
cp -r data/storage/sessions/ data/storage/sessions_backup_$(date +%Y%m%d)

# Restore backup
cp -r data/storage/sessions_backup_20260126/ data/storage/sessions/
```

## Getting Help

### Check Documentation
- Architecture: `docs/design/odcs-ide-architecture.md`
- User Guide: `docs/guides/odcs-ide-quickstart.md`
- Status: `docs/status/ide-bug-fixes-2026-01-26.md`

### Debug Mode
```python
# Add to streamlit_app_ide.py for detailed logging
import logging
logging.basicConfig(level=logging.DEBUG)
```

### Report Issues
Include:
1. Error message from logs
2. Steps to reproduce
3. Browser and OS version
4. Output of `python test_ide_simple.py`

## Advanced Debugging

### Python Debugger
```python
# Add breakpoint in code
import pdb; pdb.set_trace()

# Run with debugger
python -m pdb run_ide.py
```

### Streamlit Debug Mode
```bash
streamlit run src/odcs_agent/interface/streamlit_app_ide.py --logger.level=debug
```

### Network Debugging
```bash
# Check AWS connectivity
aws bedrock list-foundation-models --region eu-west-1 --profile tribu-aws

# Test with curl
curl -v https://bedrock-runtime.eu-west-1.amazonaws.com
```

## Quick Fixes

### Reset Everything
```bash
# Stop the app (Ctrl+C)

# Clear all data
rm -rf data/storage/sessions/*
rm -rf logs/*

# Clear Streamlit cache
rm -rf ~/.streamlit/cache

# Restart
python run_ide.py
```

### Fresh Start
```bash
# Deactivate and reactivate virtual environment
deactivate
source .venv/bin/activate  # Linux/Mac
.venv\Scripts\activate     # Windows

# Reinstall dependencies
pip install -r requirements.txt

# Run tests
python test_ide_simple.py

# Start IDE
python run_ide.py
```

## Performance Tips

1. **Close unused sessions** - Reduces memory usage
2. **Clear old logs** - Prevents disk space issues
3. **Use incremental saves** - Faster than full saves
4. **Limit chat history** - Keeps context manageable
5. **Restart periodically** - Clears memory leaks

## Security Notes

- Never commit AWS credentials
- Don't share session files (may contain sensitive data)
- Use SSO for credential management
- Rotate credentials regularly
- Check logs for PII before sharing
