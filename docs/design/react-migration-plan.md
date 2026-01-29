# React + Node.js Migration Plan

**Status**: Planning  
**Date**: 2026-01-29  
**Goal**: Migrate ODCS IDE from Streamlit to modern React + Node.js stack

## Stack Selection (2026 Best Practices)

### Frontend
- **Framework**: React 18+ with TypeScript
- **Build Tool**: Vite (replaces Create React App - deprecated)
- **State Management**: Zustand (lightweight) + TanStack Query (server state)
- **Routing**: React Router v6
- **UI Components**: Tailwind CSS + Headless UI
- **Forms**: React Hook Form + Zod validation
- **HTTP Client**: Axios with interceptors

### Backend
- **Runtime**: Node.js 20+ LTS
- **Framework**: Fastify (faster than Express, modern API)
- **Language**: TypeScript
- **Validation**: Zod (shared with frontend)
- **API Style**: RESTful + WebSocket for real-time
- **Auth**: JWT tokens
- **Python Bridge**: Child process or HTTP to existing Python agent

### Development
- **Monorepo**: pnpm workspaces
- **Linting**: ESLint + Prettier
- **Testing**: Vitest (frontend) + Supertest (backend)
- **Type Safety**: Strict TypeScript across stack

## Architecture Overview

```
odcs-ide/
├── apps/
│   ├── web/                    # React frontend (Vite)
│   └── api/                    # Node.js backend (Fastify)
├── packages/
│   ├── shared/                 # Shared types, schemas (Zod)
│   ├── ui/                     # Reusable React components
│   └── config/                 # Shared configs (ESLint, TS)
├── python-agent/               # Existing Python agent (bridge)
└── package.json                # Root workspace config
```

## Migration Strategy

### Phase 1: Setup (Week 1)
1. Initialize Vite + React + TypeScript project
2. Setup Fastify backend with TypeScript
3. Configure pnpm workspaces
4. Setup Tailwind CSS + design system
5. Create shared types package

### Phase 2: Core Components (Week 2)
1. Layout system (header, sidebar, main)
2. Navigation and routing
3. Authentication flow
4. API client setup with TanStack Query
5. Error boundaries and loading states

### Phase 3: Feature Migration (Week 3-4)
1. Welcome screen → React component
2. Template selector → React component
3. Contract editor → React component with Monaco
4. Agent chat → React component with WebSocket
5. Validation UI → React component

### Phase 4: Python Integration (Week 5)
1. Node.js → Python bridge (HTTP or child process)
2. Agent API endpoints
3. RAG system integration
4. Storage layer integration

### Phase 5: Polish & Deploy (Week 6)
1. Performance optimization
2. Accessibility audit
3. E2E testing
4. Docker containerization
5. CI/CD pipeline

## Key Design Decisions

### Why Vite over Create React App?
- CRA is deprecated and unmaintained
- Vite offers instant HMR and faster builds
- Native ES modules support
- Better TypeScript integration

### Why Fastify over Express?
- 2-3x faster performance
- Built-in TypeScript support
- Modern async/await patterns
- Better schema validation
- Active maintenance

### Why Zustand over Redux?
- Minimal boilerplate
- No providers needed
- Better TypeScript inference
- Smaller bundle size
- Easier to learn

### Why TanStack Query?
- Handles server state (caching, refetching)
- Automatic background updates
- Optimistic updates
- Request deduplication
- Industry standard for data fetching

## Component Architecture

### React Patterns (2026)

```typescript
// 1. Composition over inheritance
// 2. Custom hooks for logic reuse
// 3. Server/client state separation
// 4. Lazy loading for code splitting

// Example: Contract Editor Component
import { lazy, Suspense } from 'react';
import { useContractStore } from '@/stores/contract';
import { useContractQuery } from '@/hooks/useContractQuery';

const MonacoEditor = lazy(() => import('@monaco-editor/react'));

export function ContractEditor() {
  const { contractId } = useContractStore();
  const { data, isLoading } = useContractQuery(contractId);
  
  if (isLoading) return <EditorSkeleton />;
  
  return (
    <Suspense fallback={<EditorSkeleton />}>
      <MonacoEditor value={data.content} />
    </Suspense>
  );
}
```

### State Management Strategy

```typescript
// Zustand for client state (UI, selections)
import { create } from 'zustand';

export const useUIStore = create((set) => ({
  sidebarOpen: true,
  toggleSidebar: () => set((s) => ({ sidebarOpen: !s.sidebarOpen })),
}));

// TanStack Query for server state (contracts, templates)
import { useQuery } from '@tanstack/react-query';

export function useContractQuery(id: string) {
  return useQuery({
    queryKey: ['contract', id],
    queryFn: () => api.getContract(id),
    staleTime: 5 * 60 * 1000, // 5 minutes
  });
}
```

## API Design

### RESTful Endpoints

```typescript
// Fastify routes with TypeScript
import { FastifyInstance } from 'fastify';
import { z } from 'zod';

const ContractSchema = z.object({
  id: z.string(),
  name: z.string(),
  content: z.string(),
});

export async function contractRoutes(app: FastifyInstance) {
  // GET /api/contracts/:id
  app.get('/contracts/:id', {
    schema: {
      params: z.object({ id: z.string() }),
      response: { 200: ContractSchema },
    },
    handler: async (req, reply) => {
      const contract = await getContract(req.params.id);
      return contract;
    },
  });
  
  // POST /api/contracts
  app.post('/contracts', {
    schema: {
      body: ContractSchema.omit({ id: true }),
      response: { 201: ContractSchema },
    },
    handler: async (req, reply) => {
      const contract = await createContract(req.body);
      reply.code(201).send(contract);
    },
  });
}
```

### WebSocket for Agent Chat

```typescript
// Real-time agent communication
app.register(async (fastify) => {
  fastify.get('/ws/agent', { websocket: true }, (socket) => {
    socket.on('message', async (message) => {
      const response = await pythonAgent.chat(message);
      socket.send(JSON.stringify(response));
    });
  });
});
```

## Python Bridge Strategy

### Option 1: HTTP Bridge (Recommended)
- Keep Python agent as separate service
- Node.js proxies requests to Python
- Easier to scale independently
- Better separation of concerns

```typescript
// Node.js → Python HTTP bridge
import axios from 'axios';

const pythonAgent = axios.create({
  baseURL: process.env.PYTHON_AGENT_URL || 'http://localhost:8000',
});

export async function chatWithAgent(message: string) {
  const response = await pythonAgent.post('/chat', { message });
  return response.data;
}
```

### Option 2: Child Process
- Spawn Python process from Node.js
- Direct communication via stdin/stdout
- Simpler deployment (single container)
- Tighter coupling

```typescript
import { spawn } from 'child_process';

const pythonProcess = spawn('python', ['agent.py']);

pythonProcess.stdout.on('data', (data) => {
  // Handle agent response
});
```

## Folder Structure

```
apps/web/                       # React frontend
├── public/                     # Static assets
├── src/
│   ├── components/             # React components
│   │   ├── ui/                 # Base UI components
│   │   ├── features/           # Feature components
│   │   └── layouts/            # Layout components
│   ├── hooks/                  # Custom React hooks
│   ├── stores/                 # Zustand stores
│   ├── lib/                    # Utilities
│   ├── api/                    # API client
│   ├── routes/                 # Route definitions
│   ├── styles/                 # Global styles
│   ├── App.tsx                 # Root component
│   └── main.tsx                # Entry point
├── index.html
├── vite.config.ts
└── package.json

apps/api/                       # Node.js backend
├── src/
│   ├── routes/                 # API routes
│   ├── services/               # Business logic
│   ├── models/                 # Data models
│   ├── middleware/             # Fastify middleware
│   ├── plugins/                # Fastify plugins
│   ├── utils/                  # Utilities
│   ├── bridge/                 # Python bridge
│   ├── app.ts                  # Fastify app
│   └── server.ts               # Server entry
├── tsconfig.json
└── package.json

packages/shared/                # Shared code
├── src/
│   ├── schemas/                # Zod schemas
│   ├── types/                  # TypeScript types
│   └── constants/              # Shared constants
└── package.json
```

## Development Workflow

### Setup Commands

```bash
# Install pnpm globally
npm install -g pnpm

# Install dependencies
pnpm install

# Start development servers
pnpm dev                        # All apps
pnpm --filter web dev           # Frontend only
pnpm --filter api dev           # Backend only

# Build for production
pnpm build

# Run tests
pnpm test
```

### Environment Variables

```env
# apps/web/.env
VITE_API_URL=http://localhost:3000
VITE_WS_URL=ws://localhost:3000

# apps/api/.env
PORT=3000
PYTHON_AGENT_URL=http://localhost:8000
JWT_SECRET=your-secret-key
NODE_ENV=development
```

## Performance Optimizations

### Frontend
- Code splitting with React.lazy()
- Route-based chunking
- Image optimization with Vite
- Tree shaking (automatic with Vite)
- Memoization with useMemo/useCallback
- Virtual scrolling for large lists

### Backend
- Response caching
- Connection pooling
- Compression middleware
- Rate limiting
- Request validation at edge

## Testing Strategy

### Frontend Tests
```typescript
// Vitest + React Testing Library
import { render, screen } from '@testing-library/react';
import { ContractEditor } from './ContractEditor';

test('renders editor with contract', async () => {
  render(<ContractEditor contractId="123" />);
  expect(await screen.findByRole('textbox')).toBeInTheDocument();
});
```

### Backend Tests
```typescript
// Supertest for API testing
import { build } from './app';

test('GET /contracts/:id returns contract', async () => {
  const app = await build();
  const response = await app.inject({
    method: 'GET',
    url: '/contracts/123',
  });
  expect(response.statusCode).toBe(200);
});
```

## Deployment

### Docker Setup
```dockerfile
# Multi-stage build
FROM node:20-alpine AS builder
WORKDIR /app
COPY . .
RUN pnpm install
RUN pnpm build

FROM node:20-alpine
WORKDIR /app
COPY --from=builder /app/dist ./dist
COPY --from=builder /app/node_modules ./node_modules
CMD ["node", "dist/server.js"]
```

### Docker Compose
```yaml
version: '3.8'
services:
  web:
    build: ./apps/web
    ports:
      - "5173:5173"
  
  api:
    build: ./apps/api
    ports:
      - "3000:3000"
    environment:
      - PYTHON_AGENT_URL=http://python-agent:8000
  
  python-agent:
    build: ./python-agent
    ports:
      - "8000:8000"
```

## Migration Checklist

### Pre-Migration
- [ ] Audit current Streamlit features
- [ ] Document all user flows
- [ ] Identify reusable Python code
- [ ] Plan API contracts
- [ ] Design component hierarchy

### During Migration
- [ ] Setup monorepo structure
- [ ] Create design system
- [ ] Build core components
- [ ] Implement API layer
- [ ] Setup Python bridge
- [ ] Migrate features incrementally
- [ ] Write tests for each feature

### Post-Migration
- [ ] Performance benchmarks
- [ ] Accessibility audit (WCAG AA)
- [ ] Security review
- [ ] Load testing
- [ ] Documentation update
- [ ] User acceptance testing

## Benefits of Migration

### Developer Experience
- ✅ Hot Module Replacement (instant updates)
- ✅ Better TypeScript support
- ✅ Modern tooling (Vite, ESLint, Prettier)
- ✅ Component reusability
- ✅ Better debugging tools

### User Experience
- ✅ Faster page loads
- ✅ Smoother interactions
- ✅ Better mobile support
- ✅ Offline capabilities (PWA)
- ✅ Real-time updates (WebSocket)

### Maintainability
- ✅ Type safety across stack
- ✅ Modular architecture
- ✅ Easier testing
- ✅ Better code organization
- ✅ Industry-standard patterns

## Timeline

**Total Estimated Time**: 6 weeks

- Week 1: Setup & Infrastructure
- Week 2: Core Components
- Week 3-4: Feature Migration
- Week 5: Python Integration
- Week 6: Polish & Deploy

## Next Steps

1. Review and approve this plan
2. Setup initial project structure
3. Create design system mockups
4. Begin Phase 1 implementation

## References

- [Vite Documentation](https://vitejs.dev/)
- [React 2026 Patterns](https://patterns.dev/react/react-2026)
- [Fastify Documentation](https://fastify.dev/)
- [TanStack Query](https://tanstack.com/query)
- [Zustand](https://github.com/pmndrs/zustand)
