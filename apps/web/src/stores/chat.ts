import { create } from 'zustand';

export interface SourceDocument {
  id: string;
  title: string;
  type: string;
  category: string;
  file_path: string;
  content: string;
  tags: string[];
  quality_score: number;
}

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
  sourceDocuments?: SourceDocument[];
}

interface ChatState {
  messages: ChatMessage[];
  isStreaming: boolean;
  currentStreamContent: string;
  currentThoughtProcess: string;
  isThinking: boolean;
  currentSourceDocuments: SourceDocument[];

  addMessage: (message: Omit<ChatMessage, 'id' | 'timestamp'>) => void;
  setStreaming: (streaming: boolean) => void;
  setThinking: (thinking: boolean) => void;
  appendStreamContent: (content: string) => void;
  appendThoughtProcess: (thought: string) => void;
  setSourceDocuments: (documents: SourceDocument[]) => void;
  finalizeStream: (proposal?: ProposalData) => void;
  clearMessages: () => void;
}

export const useChatStore = create<ChatState>((set, get) => ({
  messages: [],
  isStreaming: false,
  currentStreamContent: '',
  currentThoughtProcess: '',
  isThinking: false,
  currentSourceDocuments: [],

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

  setSourceDocuments: (documents) => {
    set({ currentSourceDocuments: documents });
  },

  finalizeStream: (proposal) => {
    const { currentStreamContent, currentThoughtProcess, currentSourceDocuments } = get();
    if (currentStreamContent) {
      const message = {
        role: 'assistant' as const,
        content: currentStreamContent,
        thoughtProcess: currentThoughtProcess || undefined,
        sourceDocuments: currentSourceDocuments.length > 0 ? currentSourceDocuments : undefined,
      };
      
      // Only add proposal if it exists
      if (proposal) {
        Object.assign(message, { proposal });
      }
      
      get().addMessage(message);
    }
    set({
      currentStreamContent: '',
      currentThoughtProcess: '',
      currentSourceDocuments: [],
      isStreaming: false,
      isThinking: false,
    });
  },

  clearMessages: () =>
    set({
      messages: [],
      currentStreamContent: '',
      currentThoughtProcess: '',
      currentSourceDocuments: [],
      isThinking: false,
    }),
}));
