# Setup Guide

> **⚠️ Proof of Concept**: This setup guide is for a POC development environment only. The system is not production-ready and should not be used for critical business processes or sensitive data.

## Prerequisites

- Python 3.11+
- Node.js 18+
- pnpm (install with `npm install -g pnpm`)
- AWS CLI configured
- UV package manager

## Installation

### 1. Install UV

```powershell
# Windows PowerShell
irm https://astral.sh/uv/install.ps1 | iex

# Or with pip
pip install uv
```

### 2. Clone and Setup

```powershell
# Clone repository
git clone <repo-url>
cd odcs-ide

# Install Python dependencies
.\make.ps1 install

# Install Node.js dependencies
.\make.ps1 web-install
```

### 3. Configure AWS

```powershell
# Login to AWS SSO
.\make.ps1 aws-login

# Verify setup
.\make.ps1 validate
```

### 4. Environment Variables

Create `.env` file in project root:

```bash
# REQUIRED: Set your AWS profile and region
AWS_PROFILE=your-aws-profile
AWS_SSO_PROFILE=your-sso-profile
AWS_REGION=your-region
ODCS_LLM_MODEL_ID=your-model-id
ODCS_LLM_TEMPERATURE=0.1
PORT=3000
PYTHON_BRIDGE_URL=http://localhost:8000
CORS_ORIGIN=http://localhost:5173
```

## Running

### Full Stack

```powershell
.\make.ps1 web-full
```

Opens:
- Web: http://localhost:5173
- API: http://localhost:3000
- Python Bridge: http://localhost:8000

### Individual Services

```powershell
# Frontend only
.\make.ps1 web-dev

# API only
.\make.ps1 api-dev

# Python bridge only
.\make.ps1 python-bridge
```

## Development

### Code Quality

```powershell
# Format Python
.\make.ps1 format

# Check frontend
.\make.ps1 web-check

# Lint Python
.\make.ps1 lint
```

### Testing

```powershell
# All tests
.\make.ps1 test

# Unit tests only
.\make.ps1 test-unit

# With coverage
.\make.ps1 test-coverage
```

## Troubleshooting

### Port Already in Use

Edit `make.ps1` and change:
- `WebPort = 5173`
- `ApiPort = 3000`
- `PythonBridgePort = 8000`

### AWS Credentials Expired

```powershell
.\make.ps1 aws-login
```

### Dependencies Issues

```powershell
# Clean and reinstall
.\make.ps1 clean
.\make.ps1 install
.\make.ps1 web-install
```

## Next Steps

- Read [ARCHITECTURE.md](./ARCHITECTURE.md) for system design
- Check [README.md](../README.md) for commands
- See individual module READMEs for component details
