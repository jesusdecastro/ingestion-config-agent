import { create } from 'zustand';

export interface ProposalData {
  newContent: string;
  originalContent: string;
  reason: string;
}

export interface ChatMessage {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  timestamp: number;
  proposal?: ProposalData;
  thoughtProcess?: string;
}

interface ChatState {
  messages: ChatMessage[];
  isStreaming: boolean;
  currentStreamContent: string;
  currentThoughtProcess: string;
  isThinking: boolean;

  addMessage: (message: Omit<ChatMessage, 'id' | 'timestamp'>) => void;
  setStreaming: (streaming: boolean) => void;
  setThinking: (thinking: boolean) => void;
  appendStreamContent: (content: string) => void;
  appendThoughtProcess: (thought: string) => void;
  finalizeStream: (proposal?: ProposalData) => void;
  clearMessages: () => void;
}

export const useChatStore = create<ChatState>((set, get) => ({
  messages: [],
  isStreaming: false,
  currentStreamContent: '',
  currentThoughtProcess: '',
  isThinking: false,

  addMessage: (message) => {
    const newMessage: ChatMessage = {
      ...message,
      id: crypto.randomUUID(),
      timestamp: Date.now(),
    };
    set((state) => ({ messages: [...state.messages, newMessage] }));
  },

  setStreaming: (streaming) => set({ isStreaming: streaming }),

  setThinking: (thinking) => set({ isThinking: thinking }),

  appendStreamContent: (content) => {
    set((state) => ({
      currentStreamContent: state.currentStreamContent + content,
    }));
  },

  appendThoughtProcess: (thought) => {
    set((state) => ({
      currentThoughtProcess: state.currentThoughtProcess + thought,
    }));
  },

  finalizeStream: (proposal) => {
    const { currentStreamContent, currentThoughtProcess } = get();
    if (currentStreamContent) {
      get().addMessage({
        role: 'assistant',
        content: currentStreamContent,
        proposal,
        thoughtProcess: currentThoughtProcess || undefined,
      });
    }
    set({
      currentStreamContent: '',
      currentThoughtProcess: '',
      isStreaming: false,
      isThinking: false,
    });
  },

  clearMessages: () =>
    set({
      messages: [],
      currentStreamContent: '',
      currentThoughtProcess: '',
      isThinking: false,
    }),
}));
