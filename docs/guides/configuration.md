# Configuration Guide

## Overview

ODCS Agent uses a centralized configuration system based on environment variables. All configuration is loaded from `.env` files and propagated throughout the application.

## Configuration Hierarchy

```
.env (root)
├── backend/config.py (Python backend)
├── apps/api/config.py (Python bridge)
├── apps/api/.env (Node.js API)
└── apps/web/.env.local (React frontend)
```

## Root Configuration (.env)

The root `.env` file contains all shared configuration for the entire application.

### Setup

1. Copy `.env.example` to `.env`:
   ```bash
   cp .env.example .env
   ```

2. Update with your settings:
   ```bash
   # Edit .env with your values
   ```

### Key Sections

#### Environment
```env
ODCS_ENVIRONMENT=local  # local, development, staging, production
DEBUG=true              # Enable debug mode
```

#### LLM Configuration
```env
ODCS_LLM_PROVIDER=bedrock
ODCS_LLM_MODEL_ID=eu.anthropic.claude-sonnet-4-5-20250929-v1:0
ODCS_LLM_TEMPERATURE=0.3
ODCS_LLM_MAX_TOKENS=4096
```

#### AWS Configuration
```env
AWS_REGION=eu-west-1
AWS_PROFILE=default          # Your AWS profile (private - not in repo)
ODCS_S3_BUCKET=              # Optional S3 bucket
ODCS_BEDROCK_REGION=eu-west-1
```

#### RAG Configuration
```env
ODCS_VECTOR_STORE=faiss
ODCS_EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2
ODCS_CHUNK_SIZE=500
ODCS_CHUNK_OVERLAP=50
ODCS_SEARCH_K=5
```

#### Service Ports
```env
# Python Bridge (FastAPI)
PYTHON_BRIDGE_HOST=localhost
PYTHON_BRIDGE_PORT=8000

# Node.js API
API_HOST=localhost
API_PORT=3000

# React Frontend
WEB_HOST=localhost
WEB_PORT=5173
```

## Backend Configuration (Python)

### Accessing Configuration

```python
from backend.config import config

# Access any configuration
print(config.llm.model_id)
print(config.aws.region)
print(config.rag.chunk_size)

# Check environment
if config.is_production:
    # Production-specific code
    pass
```

### Configuration Structure

```python
config.llm              # LLM provider settings
config.agent            # Strands Agent settings
config.aws              # AWS credentials and regions
config.rag              # RAG system settings
config.api              # API server settings
config.python_bridge    # Python bridge settings
config.web              # Frontend settings
config.security         # Security settings
```

## Python Bridge Configuration

The Python bridge loads configuration from both root `.env` and backend config:

```python
from apps.api.config import config

# Access Python bridge config
print(config.HOST)
print(config.PORT)

# Access backend config
print(config.BACKEND_CONFIG.llm.model_id)
```

## Node.js API Configuration

The Node.js API uses its own `.env` file:

```bash
# apps/api/.env
API_HOST=localhost
API_PORT=3000
PYTHON_BRIDGE_URL=http://localhost:8000
```

Access in Node.js:
```javascript
const apiUrl = process.env.PYTHON_BRIDGE_URL;
const apiPort = process.env.API_PORT;
```

## React Frontend Configuration

The React frontend uses `.env.local` for local development:

```bash
# apps/web/.env.local
VITE_API_URL=http://localhost:3000
VITE_ENVIRONMENT=local
VITE_DEBUG=true
```

Access in React:
```typescript
const apiUrl = import.meta.env.VITE_API_URL;
const debug = import.meta.env.VITE_DEBUG === 'true';
```

## Private Configuration

Some configuration should never be committed to the repository:

- `AWS_PROFILE` - Your personal AWS profile
- `AWS_ACCESS_KEY_ID` - AWS credentials
- `AWS_SECRET_ACCESS_KEY` - AWS credentials
- Any API keys or tokens

These are already in `.gitignore` via the `.env` file exclusion.

## Environment-Specific Configuration

### Local Development

```env
ODCS_ENVIRONMENT=local
DEBUG=true
AWS_PROFILE=default
```

### Staging

```env
ODCS_ENVIRONMENT=staging
DEBUG=false
AWS_REGION=eu-west-1
ODCS_S3_BUCKET=odcs-staging
```

### Production

```env
ODCS_ENVIRONMENT=production
DEBUG=false
AWS_REGION=eu-west-1
ODCS_S3_BUCKET=odcs-prod
USE_SECRETS_MANAGER=true
```

## Configuration Validation

The configuration system validates types and provides sensible defaults:

```python
# All values are type-checked
config.llm.temperature  # float, default 0.3
config.rag.chunk_size   # int, default 500
config.aws.region       # str, default eu-west-1

# Invalid values raise errors
# config.llm.temperature = "invalid"  # TypeError
```

## Adding New Configuration

To add new configuration:

1. **Add to `.env.example`**:
   ```env
   MY_NEW_SETTING=default_value
   ```

2. **Add to `backend/config.py`**:
   ```python
   @dataclass(frozen=True)
   class MyConfig:
       my_setting: str = os.getenv("MY_NEW_SETTING", "default_value")
   ```

3. **Add to `AppConfig`**:
   ```python
   @dataclass(frozen=True)
   class AppConfig:
       my_config: MyConfig = MyConfig()
   ```

4. **Use in code**:
   ```python
   from backend.config import config
   print(config.my_config.my_setting)
   ```

## Troubleshooting

### Configuration Not Loading

1. Check `.env` file exists in root directory
2. Verify environment variables are set:
   ```bash
   echo $ODCS_ENVIRONMENT
   ```
3. Restart services after changing `.env`

### AWS Profile Not Found

1. Verify AWS profile exists:
   ```bash
   aws configure list --profile your-profile
   ```
2. Update `AWS_PROFILE` in `.env`
3. Run AWS SSO login:
   ```bash
   aws sso login --profile your-profile
   ```

### Port Already in Use

1. Check which process is using the port:
   ```bash
   lsof -i :8000  # Python bridge
   lsof -i :3000  # Node.js API
   lsof -i :5173  # React frontend
   ```
2. Update port in `.env` if needed
3. Restart services

## Best Practices

1. **Never commit `.env`** - Use `.env.example` for documentation
2. **Use environment-specific values** - Different settings for dev/staging/prod
3. **Validate on startup** - Check required configuration is present
4. **Document defaults** - Make defaults clear in `.env.example`
5. **Use type hints** - Ensure configuration is properly typed
6. **Centralize configuration** - Avoid hardcoding values throughout codebase

## References

- [Backend Configuration](../../backend/config.py)
- [Python Bridge Configuration](../../apps/api/config.py)
- [Environment Variables](https://12factor.net/config)
