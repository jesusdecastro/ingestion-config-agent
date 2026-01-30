# ODCS Agent API

Node.js/Express API server that bridges the React frontend with the Python backend agent.

## Overview

The API server provides:
- REST endpoints for contract operations
- WebSocket support for real-time agent communication
- Python bridge integration for agent execution
- Session management and state persistence

## Architecture

```
apps/api/
├── src/
│   ├── app.ts           # Express application setup
│   ├── server.ts        # Server initialization
│   ├── routes/          # API route handlers
│   └── services/        # Business logic services
├── python_bridge.py     # FastAPI Python bridge
├── package.json         # Dependencies
└── tsconfig.json        # TypeScript configuration
```

## Setup

### Prerequisites

- Node.js 18+
- Python 3.11+
- AWS credentials configured

### Installation

```bash
cd apps/api
pnpm install
```

### Environment Variables

Create `.env` file:

```env
PYTHON_BRIDGE_URL=http://localhost:8000
API_PORT=3000
NODE_ENV=development
```

## Running

### Development

```bash
# Start API server
pnpm dev

# Or use make.ps1
.\make.ps1 api-dev
```

### Production

```bash
pnpm build
pnpm start
```

## API Endpoints

### Health Check

```
GET /health
```

Returns server status and dependencies.

### Contract Operations

```
POST /api/contracts/generate
POST /api/contracts/validate
GET /api/contracts/:id
```

### Agent Communication

```
WebSocket /ws/agent
```

Real-time agent message streaming.

## Python Bridge

The `python_bridge.py` file provides FastAPI integration with the Python backend:

```bash
# Start Python bridge
cd apps/api
uv run uvicorn python_bridge:app --reload --port 8000
```

### Bridge Endpoints

- `GET /health` - Health check
- `POST /generate-contract` - Generate ODCS contract
- `POST /validate-contract` - Validate contract
- `POST /chat` - Chat with agent

## Testing

```bash
# Run tests
pnpm test

# Run with coverage
pnpm test:coverage
```

## Deployment

### Docker

```bash
docker build -t odcs-api .
docker run -p 3000:3000 odcs-api
```

### AWS Lambda

The API can be deployed to AWS Lambda using the Terraform configuration in `infrastructure/`.

## Troubleshooting

### Python Bridge Connection Issues

1. Verify Python bridge is running: `curl http://localhost:8000/health`
2. Check environment variables in `.env`
3. Verify AWS credentials are configured
4. Check logs for connection errors

### API Server Won't Start

1. Check port 3000 is available
2. Verify Node.js version: `node --version`
3. Check for missing dependencies: `pnpm install`
4. Review error logs

## Documentation

- [API Documentation](../../docs/api/)
- [Architecture](../../docs/ARCHITECTURE.md)
- [Setup Guide](../../docs/SETUP.md)

## Contributing

Follow the project's code standards:
- TypeScript strict mode
- ESLint configuration
- Prettier formatting
- Unit tests for new features

## License

See LICENSE file in project root.
