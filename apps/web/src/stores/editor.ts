import { create } from 'zustand';

export type EditorFormat = 'json' | 'yaml';

export interface PendingApproval {
  newContent: string;
  reason: string;
  originalContent: string;
  timestamp: number;
}

interface EditorState {
  // Content
  content: string;
  format: EditorFormat;
  isDirty: boolean;

  // Approval system
  pendingApproval: PendingApproval | null;

  // Actions
  setContent: (content: string) => void;
  setFormat: (format: EditorFormat) => void;
  setPendingApproval: (approval: PendingApproval | null) => void;
  acceptApproval: () => void;
  rejectApproval: () => void;
  markClean: () => void;
}

export const useEditorStore = create<EditorState>((set, get) => ({
  content: '{}',
  format: 'json',
  isDirty: false,
  pendingApproval: null,

  setContent: (content) => set({ content, isDirty: true }),

  setFormat: (format) => set({ format }),

  setPendingApproval: (approval) => set({ pendingApproval: approval }),

  acceptApproval: () => {
    const { pendingApproval } = get();
    if (pendingApproval) {
      set({
        content: pendingApproval.newContent,
        pendingApproval: null,
        isDirty: true,
      });
    }
  },

  rejectApproval: () => set({ pendingApproval: null }),

  markClean: () => set({ isDirty: false }),
}));
