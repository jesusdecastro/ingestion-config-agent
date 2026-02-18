import axios from 'axios';

const PYTHON_AGENT_URL = process.env.PYTHON_AGENT_URL || 'http://localhost:8000';

const pythonClient = axios.create({
  baseURL: PYTHON_AGENT_URL,
  timeout: 60000,
  headers: {
    'Content-Type': 'application/json',
  },
});

export interface ChatRequest {
  message: string;
  context?: string;
  sessionId?: string;
}

export interface ChatResponse {
  response: string;
  proposal?: {
    newContent: string;
    reason: string;
    originalContent: string;
  };
  source_documents?: Array<{
    id: string;
    title: string;
    type: string;
    category: string;
    file_path: string;
    content: string;
    tags: string[];
    quality_score: number;
  }>;
}

export interface ValidateRequest {
  content: string;
  format: 'json' | 'yaml';
}

export interface ValidateResponse {
  valid: boolean;
  errors?: string[];
  warnings?: string[];
}

export const pythonBridge = {
  async chat(request: ChatRequest): Promise<ChatResponse> {
    try {
      const response = await pythonClient.post('/agent/chat', request);
      return response.data;
    } catch (error) {
      console.error('Python bridge chat error:', error);
      throw new Error('Failed to communicate with Python agent');
    }
  },

  async validate(request: ValidateRequest): Promise<ValidateResponse> {
    try {
      const response = await pythonClient.post('/agent/validate', request);
      return response.data;
    } catch (error) {
      console.error('Python bridge validate error:', error);
      throw new Error('Failed to validate with Python agent');
    }
  },

  async healthCheck(): Promise<boolean> {
    try {
      const response = await pythonClient.get('/health');
      return response.status === 200;
    } catch {
      return false;
    }
  },
};
