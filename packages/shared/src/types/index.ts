import { z } from 'zod';
import {
  ChatMessageSchema,
  ChatResponseSchema,
  ValidateRequestSchema,
  ValidateResponseSchema,
  TemplateSchema,
} from '../schemas';

export type ChatMessage = z.infer<typeof ChatMessageSchema>;
export type ChatResponse = z.infer<typeof ChatResponseSchema>;
export type ValidateRequest = z.infer<typeof ValidateRequestSchema>;
export type ValidateResponse = z.infer<typeof ValidateResponseSchema>;
export type Template = z.infer<typeof TemplateSchema>;

export type EditorFormat = 'json' | 'yaml';

export interface PendingApproval {
  newContent: string;
  reason: string;
  originalContent: string;
  timestamp: number;
}
