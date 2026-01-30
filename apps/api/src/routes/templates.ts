import { FastifyInstance } from 'fastify';

// TODO: Integrate with Python storage layer
const mockTemplates = [
  {
    id: 'basic-json',
    name: 'Basic JSON Contract',
    description: 'Simple DataContract template in JSON format',
    format: 'json',
    content: JSON.stringify(
      {
        dataContractSpecification: '0.9.3',
        id: 'my-data-contract',
        info: {
          title: 'My Data Contract',
          version: '1.0.0',
        },
      },
      null,
      2
    ),
  },
  {
    id: 'basic-yaml',
    name: 'Basic YAML Contract',
    description: 'Simple DataContract template in YAML format',
    format: 'yaml',
    content: `dataContractSpecification: 0.9.3
id: my-data-contract
info:
  title: My Data Contract
  version: 1.0.0`,
  },
];

export async function templatesRoutes(app: FastifyInstance) {
  app.get('/', async () => {
    return { templates: mockTemplates };
  });

  app.get('/:id', async (request, reply) => {
    const { id } = request.params as { id: string };
    const template = mockTemplates.find((t) => t.id === id);

    if (!template) {
      return reply.code(404).send({ error: 'Template not found' });
    }

    return template;
  });
}
