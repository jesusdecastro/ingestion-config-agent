import { buildApp } from './app';

const PORT = parseInt(process.env.PORT || '3000', 10);
const HOST = process.env.HOST || '0.0.0.0';

async function start() {
  try {
    const app = await buildApp();
    
    await app.listen({ port: PORT, host: HOST });
    
    console.log(`🚀 Server running at http://${HOST}:${PORT}`);
    console.log(`📝 Health check: http://${HOST}:${PORT}/health`);
  } catch (err) {
    console.error('Failed to start server:', err);
    process.exit(1);
  }
}

start();
