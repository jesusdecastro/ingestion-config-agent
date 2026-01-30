import { z } from 'zod';

export const TemplateSchema = z.object({
  id: z.string(),
  name: z.string(),
  description: z.string().optional(),
  category: z.string(),
  industry: z.string().optional(),
  complexity: z.enum(['beginner', 'intermediate', 'advanced']),
  content: z.string(),
  tags: z.array(z.string()).optional(),
});

export type Template = z.infer<typeof TemplateSchema>;
