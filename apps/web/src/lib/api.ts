import axios from 'axios';

const api = axios.create({
  baseURL: '/api',
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor
api.interceptors.request.use(
  (config) => {
    return config;
  },
  (error) => Promise.reject(error)
);

// Response interceptor
api.interceptors.response.use(
  (response) => response,
  (error) => {
    console.error('API Error:', error);
    return Promise.reject(error);
  }
);

export default api;

// Agent API
export const agentAPI = {
  chat: async (message: string, context?: string) => {
    const response = await api.post('/agent/chat', { message, context });
    return response.data;
  },

  validate: async (content: string, format: 'json' | 'yaml') => {
    const response = await api.post('/agent/validate', { content, format });
    return response.data;
  },
};

// Templates API
export const templatesAPI = {
  list: async () => {
    const response = await api.get('/templates');
    return response.data;
  },

  get: async (id: string) => {
    const response = await api.get(`/templates/${id}`);
    return response.data;
  },
};
