import { create } from 'zustand';
import yaml from 'js-yaml';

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

/**
 * Convert content between JSON and YAML formats.
 */
function convertFormat(content: string, fromFormat: EditorFormat, toFormat: EditorFormat): string {
  if (!content || content.trim() === '' || fromFormat === toFormat) {
    return content;
  }

  try {
    // Parse from source format
    let data: any;
    if (fromFormat === 'json') {
      data = JSON.parse(content);
    } else {
      data = yaml.load(content);
    }

    // Convert to target format
    if (toFormat === 'json') {
      return JSON.stringify(data, null, 2);
    } else {
      return yaml.dump(data, {
        indent: 2,
        lineWidth: 120,
        noRefs: true,
        sortKeys: false,
      });
    }
  } catch (error) {
    console.error('Format conversion error:', error);
    // Return original content if conversion fails
    return content;
  }
}

export const useEditorStore = create<EditorState>((set, get) => ({
  content: '{}',
  format: 'json',
  isDirty: false,
  pendingApproval: null,

  setContent: (content) => set({ content, isDirty: true }),

  setFormat: (format) => {
    const { content: currentContent, format: currentFormat } = get();
    
    // Convert content to new format
    const convertedContent = convertFormat(currentContent, currentFormat, format);
    
    set({ 
      format, 
      content: convertedContent,
      isDirty: true 
    });
  },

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
