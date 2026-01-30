import Fastify from 'fastify';
import cors from '@fastify/cors';
import websocket from '@fastify/websocket';
import { agentRoutes } from './routes/agent';
import { templatesRoutes } from './routes/templates';

export async function buildApp() {
  const app = Fastify({
    logger: {
      level: process.env.LOG_LEVEL || 'info',
    },
  });

  // Plugins
  await app.register(cors, {
    origin: process.env.CORS_ORIGIN || 'http://localhost:5173',
    credentials: true,
  });

  await app.register(websocket);

  // Health check
  app.get('/health', async () => ({ status: 'ok' }));

  // Routes
  await app.register(agentRoutes, { prefix: '/api/agent' });
  await app.register(templatesRoutes, { prefix: '/api/templates' });

  return app;
}
