import { useCallback, useEffect, useRef } from 'react';
import { useChatStore } from '../stores/chat';
import { useEditorStore } from '../stores/editor';

interface AgentMessage {
  type: 'thinking' | 'thought' | 'stream' | 'proposal' | 'complete' | 'error';
  content?: string;
  thought?: string;
  proposal?: {
    newContent: string;
    reason: string;
    originalContent: string;
  };
  error?: string;
}

export function useAgentWebSocket() {
  const wsRef = useRef<WebSocket | null>(null);
  const reconnectTimeoutRef = useRef<NodeJS.Timeout>();

  const {
    appendStreamContent,
    appendThoughtProcess,
    finalizeStream,
    setStreaming,
    setThinking,
    addMessage,
  } = useChatStore();
  const { setPendingApproval, content } = useEditorStore();

  const connect = useCallback(() => {
    if (wsRef.current?.readyState === WebSocket.OPEN) return;

    const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
    const ws = new WebSocket(`${protocol}//${window.location.host}/api/agent/ws`);

    ws.onopen = () => {
      console.log('WebSocket connected');
    };

    ws.onmessage = (event) => {
      try {
        const message: AgentMessage = JSON.parse(event.data);

        switch (message.type) {
          case 'thinking':
            // Agent started thinking
            setThinking(true);
            break;

          case 'thought':
            // Stream thought process
            if (message.thought) {
              appendThoughtProcess(message.thought);
            }
            break;

          case 'stream':
            // Stream final response (thought process complete)
            setThinking(false);
            if (message.content) {
              appendStreamContent(message.content);
            }
            break;

          case 'proposal':
            if (message.proposal) {
              setPendingApproval({
                ...message.proposal,
                timestamp: Date.now(),
              });
            }
            break;

          case 'complete':
            finalizeStream();
            break;

          case 'error':
            console.error('Agent error:', message.error);
            addMessage({
              role: 'assistant',
              content: `Error: ${message.error}`,
            });
            setStreaming(false);
            setThinking(false);
            break;
        }
      } catch (error) {
        console.error('Failed to parse WebSocket message:', error);
      }
    };

    ws.onerror = (error) => {
      console.error('WebSocket error:', error);
    };

    ws.onclose = () => {
      console.log('WebSocket disconnected');
      wsRef.current = null;

      // Reconnect after 3 seconds
      reconnectTimeoutRef.current = setTimeout(() => {
        connect();
      }, 3000);
    };

    wsRef.current = ws;
  }, [
    appendStreamContent,
    appendThoughtProcess,
    finalizeStream,
    setStreaming,
    setThinking,
    addMessage,
    setPendingApproval,
  ]);

  const sendMessage = useCallback(
    (message: string) => {
      if (wsRef.current?.readyState === WebSocket.OPEN) {
        setStreaming(true);
        wsRef.current.send(
          JSON.stringify({
            message,
            context: content,
          })
        );
      } else {
        console.error('WebSocket not connected');
      }
    },
    [content, setStreaming]
  );

  const disconnect = useCallback(() => {
    if (reconnectTimeoutRef.current) {
      clearTimeout(reconnectTimeoutRef.current);
    }
    if (wsRef.current) {
      wsRef.current.close();
      wsRef.current = null;
    }
  }, []);

  useEffect(() => {
    connect();
    return () => disconnect();
  }, [connect, disconnect]);

  return { sendMessage, isConnected: wsRef.current?.readyState === WebSocket.OPEN };
}
