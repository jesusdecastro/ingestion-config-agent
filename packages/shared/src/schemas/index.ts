import { z } from 'zod';

export const ChatMessageSchema = z.object({
  message: z.string().min(1),
  context: z.string().optional(),
  sessionId: z.string().optional(),
});

export const ChatResponseSchema = z.object({
  response: z.string(),
  proposal: z
    .object({
      newContent: z.string(),
      reason: z.string(),
      originalContent: z.string(),
    })
    .optional(),
});

export const ValidateRequestSchema = z.object({
  content: z.string().min(1),
  format: z.enum(['json', 'yaml']),
});

export const ValidateResponseSchema = z.object({
  valid: z.boolean(),
  errors: z.array(z.string()).optional(),
  warnings: z.array(z.string()).optional(),
});

export const TemplateSchema = z.object({
  id: z.string(),
  name: z.string(),
  description: z.string(),
  format: z.enum(['json', 'yaml']),
  content: z.string(),
});
