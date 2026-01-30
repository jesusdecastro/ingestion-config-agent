import { create } from 'zustand';
import { persist } from 'zustand/middleware';

export interface WorkspaceConfig {
  basePath: string;
  sessionsPath: string;
  exportsPath: string;
  isConfigured: boolean;
}

export interface ProjectSession {
  id: string;
  name: string;
  description: string;
  path: string;
  lastModified: string;
  contractCount: number;
  tags: string[];
}

interface WorkspaceState {
  config: WorkspaceConfig;
  sessions: ProjectSession[];
  currentSessionId: string | null;
  isLoading: boolean;

  // Config actions
  setBasePath: (path: string) => void;
  setSessionsPath: (path: string) => void;
  setExportsPath: (path: string) => void;
  completeSetup: () => void;
  resetConfig: () => void;

  // Session actions
  loadSessions: () => Promise<void>;
  createSession: (
    session: Omit<ProjectSession, 'id' | 'lastModified' | 'contractCount'>
  ) => Promise<void>;
  updateSession: (id: string, updates: Partial<ProjectSession>) => Promise<void>;
  deleteSession: (id: string) => Promise<void>;
  setCurrentSession: (id: string | null) => void;
  getCurrentSession: () => ProjectSession | null;
}

const defaultConfig: WorkspaceConfig = {
  basePath: '',
  sessionsPath: '',
  exportsPath: '',
  isConfigured: false,
};

const API_BASE = 'http://localhost:8000';

export const useWorkspaceStore = create<WorkspaceState>()(
  persist(
    (set, get) => ({
      config: defaultConfig,
      sessions: [],
      currentSessionId: null,
      isLoading: false,

      // Config actions
      setBasePath: (path) =>
        set((state) => ({
          config: {
            ...state.config,
            basePath: path,
            sessionsPath: `${path}/sessions`,
            exportsPath: `${path}/exports`,
          },
        })),

      setSessionsPath: (path) =>
        set((state) => ({
          config: { ...state.config, sessionsPath: path },
        })),

      setExportsPath: (path) =>
        set((state) => ({
          config: { ...state.config, exportsPath: path },
        })),

      completeSetup: () =>
        set((state) => ({
          config: { ...state.config, isConfigured: true },
        })),

      resetConfig: () =>
        set({
          config: defaultConfig,
          sessions: [],
          currentSessionId: null,
        }),

      // Session actions
      loadSessions: async () => {
        const { config } = get();
        if (!config.sessionsPath) return;

        set({ isLoading: true });
        try {
          const response = await fetch(
            `${API_BASE}/projects/list?base_path=${encodeURIComponent(config.sessionsPath)}`
          );

          if (!response.ok) {
            throw new Error('Failed to load projects');
          }

          const sessions = await response.json();
          set({ sessions, isLoading: false });
        } catch (error) {
          console.error('Failed to load sessions:', error);
          set({ isLoading: false });
        }
      },

      createSession: async (session) => {
        try {
          const response = await fetch(`${API_BASE}/projects/create`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(session),
          });

          if (!response.ok) {
            // Try to extract error message from response
            let errorMessage = 'Failed to create project';
            try {
              const errorData = await response.json();
              if (errorData.detail) {
                errorMessage = errorData.detail;
              } else if (errorData.message) {
                errorMessage = errorData.message;
              } else if (errorData.error) {
                errorMessage = errorData.error;
              }
            } catch {
              // If response is not JSON, use status text
              errorMessage = `Failed to create project: ${response.statusText}`;
            }
            throw new Error(errorMessage);
          }

          const newSession = await response.json();
          set((state) => ({
            sessions: [...state.sessions, newSession],
          }));
        } catch (error) {
          console.error('Failed to create session:', error);
          throw error;
        }
      },

      updateSession: async (id, updates) => {
        const { config } = get();

        try {
          const response = await fetch(
            `${API_BASE}/projects/${id}/update?base_path=${encodeURIComponent(config.sessionsPath)}`,
            {
              method: 'PUT',
              headers: { 'Content-Type': 'application/json' },
              body: JSON.stringify(updates),
            }
          );

          if (!response.ok) {
            throw new Error('Failed to update project');
          }

          const updatedSession = await response.json();
          set((state) => ({
            sessions: state.sessions.map((s) => (s.id === id ? updatedSession : s)),
          }));
        } catch (error) {
          console.error('Failed to update session:', error);
          throw error;
        }
      },

      deleteSession: async (id) => {
        const { config } = get();

        try {
          const response = await fetch(
            `${API_BASE}/projects/${id}/delete?base_path=${encodeURIComponent(config.sessionsPath)}`,
            {
              method: 'DELETE',
            }
          );

          if (!response.ok) {
            // Try to extract error message from response
            let errorMessage = 'Failed to delete project';
            try {
              const errorData = await response.json();
              if (errorData.detail) {
                errorMessage = errorData.detail;
              } else if (errorData.message) {
                errorMessage = errorData.message;
              } else if (errorData.error) {
                errorMessage = errorData.error;
              }
            } catch {
              // If response is not JSON, use status text
              errorMessage = `Failed to delete project: ${response.statusText}`;
            }
            throw new Error(errorMessage);
          }

          set((state) => ({
            sessions: state.sessions.filter((s) => s.id !== id),
            currentSessionId: state.currentSessionId === id ? null : state.currentSessionId,
          }));
        } catch (error) {
          console.error('Failed to delete session:', error);
          throw error;
        }
      },

      setCurrentSession: (id) => set({ currentSessionId: id }),

      getCurrentSession: () => {
        const { sessions, currentSessionId } = get();
        return sessions.find((s) => s.id === currentSessionId) || null;
      },
    }),
    {
      name: 'workspace-config',
    }
  )
);
