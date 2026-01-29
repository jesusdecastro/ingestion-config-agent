import { create } from 'zustand';
import { persist } from 'zustand/middleware';

export interface ContractMetadata {
  id: string;
  name: string;
  description: string;
  owner: string;
  tags: string[];
  createdAt: string;
  modifiedAt: string;
}

interface ContractState {
  metadata: ContractMetadata;
  
  // Actions
  updateMetadata: (updates: Partial<ContractMetadata>) => void;
  setName: (name: string) => void;
  setDescription: (description: string) => void;
  setOwner: (owner: string) => void;
  addTag: (tag: string) => void;
  removeTag: (tag: string) => void;
  resetMetadata: () => void;
}

const defaultMetadata: ContractMetadata = {
  id: crypto.randomUUID(),
  name: 'Untitled Contract',
  description: '',
  owner: '',
  tags: [],
  createdAt: new Date().toISOString(),
  modifiedAt: new Date().toISOString(),
};

export const useContractStore = create<ContractState>()(
  persist(
    (set) => ({
      metadata: defaultMetadata,
      
      updateMetadata: (updates) =>
        set((state) => ({
          metadata: {
            ...state.metadata,
            ...updates,
            modifiedAt: new Date().toISOString(),
          },
        })),
      
      setName: (name) =>
        set((state) => ({
          metadata: {
            ...state.metadata,
            name,
            modifiedAt: new Date().toISOString(),
          },
        })),
      
      setDescription: (description) =>
        set((state) => ({
          metadata: {
            ...state.metadata,
            description,
            modifiedAt: new Date().toISOString(),
          },
        })),
      
      setOwner: (owner) =>
        set((state) => ({
          metadata: {
            ...state.metadata,
            owner,
            modifiedAt: new Date().toISOString(),
          },
        })),
      
      addTag: (tag) =>
        set((state) => ({
          metadata: {
            ...state.metadata,
            tags: [...new Set([...state.metadata.tags, tag])],
            modifiedAt: new Date().toISOString(),
          },
        })),
      
      removeTag: (tag) =>
        set((state) => ({
          metadata: {
            ...state.metadata,
            tags: state.metadata.tags.filter((t) => t !== tag),
            modifiedAt: new Date().toISOString(),
          },
        })),
      
      resetMetadata: () =>
        set({
          metadata: {
            ...defaultMetadata,
            id: crypto.randomUUID(),
            createdAt: new Date().toISOString(),
            modifiedAt: new Date().toISOString(),
          },
        }),
    }),
    {
      name: 'contract-metadata',
    }
  )
);
