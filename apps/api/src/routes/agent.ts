import { FastifyInstance } from 'fastify';
import { pythonBridge } from '../services/pythonBridge';

export async function agentRoutes(app: FastifyInstance) {
  // REST endpoint for chat
  app.post('/chat', async (request, reply) => {
    const { message, context } = request.body as {
      message: string;
      context?: string;
    };

    if (!message) {
      return reply.code(400).send({ error: 'Message is required' });
    }

    try {
      const response = await pythonBridge.chat({ message, context });
      return response;
    } catch (error) {
      app.log.error(error);
      return reply.code(500).send({ error: 'Failed to process chat request' });
    }
  });

  // WebSocket endpoint for streaming chat
  app.get('/ws', { websocket: true }, (socket, request) => {
    app.log.info('WebSocket client connected');

    socket.on('message', async (data: Buffer) => {
      try {
        const { message, context } = JSON.parse(data.toString());

        // Send initial acknowledgment
        socket.send(
          JSON.stringify({
            type: 'stream',
            content: 'Processing request...\n',
          })
        );

        // Call Python agent (non-streaming for now)
        const response = await pythonBridge.chat({ message, context });

        // Send source documents if available
        if (response.source_documents && response.source_documents.length > 0) {
          socket.send(
            JSON.stringify({
              type: 'sources',
              sources: response.source_documents,
            })
          );
        }

        // Send response content in chunks for better UX
        const words = response.response.split(' ');
        let currentChunk = '';
        
        for (let i = 0; i < words.length; i++) {
          currentChunk += words[i] + ' ';
          
          // Send chunks of ~10 words
          if (i % 10 === 9 || i === words.length - 1) {
            socket.send(
              JSON.stringify({
                type: 'stream',
                content: currentChunk,
              })
            );
            currentChunk = '';
            // Small delay for streaming effect
            await new Promise(resolve => setTimeout(resolve, 50));
          }
        }

        // Send proposal if exists
        if (response.proposal) {
          socket.send(
            JSON.stringify({
              type: 'proposal',
              proposal: response.proposal,
            })
          );
        }

        // Send complete signal
        socket.send(
          JSON.stringify({
            type: 'complete',
          })
        );
      } catch (error) {
        app.log.error('WebSocket error:', error);
        socket.send(
          JSON.stringify({
            type: 'error',
            error: error instanceof Error ? error.message : 'Failed to process message',
          })
        );
      }
    });

    socket.on('close', () => {
      app.log.info('WebSocket client disconnected');
    });
  });

  // Validate endpoint
  app.post('/validate', async (request, reply) => {
    const { content, format } = request.body as {
      content: string;
      format: 'json' | 'yaml';
    };

    if (!content) {
      return reply.code(400).send({ error: 'Content is required' });
    }

    try {
      const result = await pythonBridge.validate({ content, format });
      return result;
    } catch (error) {
      app.log.error(error);
      return reply.code(500).send({ error: 'Failed to validate content' });
    }
  });
}
