import { z } from 'zod';

export const ContractSchema = z.object({
  id: z.string().uuid(),
  name: z.string().min(1).max(255),
  content: z.string(),
  metadata: z.object({
    version: z.string().optional(),
    description: z.string().optional(),
    tags: z.array(z.string()).optional(),
  }).optional(),
  createdAt: z.string().datetime(),
  updatedAt: z.string().datetime(),
});

export const CreateContractSchema = ContractSchema.omit({
  id: true,
  createdAt: true,
  updatedAt: true,
});

export const UpdateContractSchema = CreateContractSchema.partial();

export type Contract = z.infer<typeof ContractSchema>;
export type CreateContract = z.infer<typeof CreateContractSchema>;
export type UpdateContract = z.infer<typeof UpdateContractSchema>;
