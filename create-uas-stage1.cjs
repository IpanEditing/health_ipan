// Tahap 1 — workflow "si-sehat UAS":
// Manual Trigger → Set (pesan) → Telegram
const fs = require('fs');
const crypto = require('crypto');

const OUTPUT = 'n8n/workflows/si-sehat-uas.json';
const uuid = () => crypto.randomUUID();

const workflow = {
  id: 'RFpJTkVe7rCQ1vXQ',
  name: 'si-sehat UAS',
  active: false,
  isArchived: false,
  nodes: [
    {
      parameters: {},
      id: uuid(),
      name: 'Saat diklik',
      type: 'n8n-nodes-base.manualTrigger',
      typeVersion: 1,
      position: [0, 0],
    },
    {
      parameters: {
        mode: 'manual',
        assignments: {
          assignments: [
            {
              id: uuid(),
              name: 'pesan',
              value: 'Halo! Ini pesan dari workflow si-sehat UAS.',
              type: 'string',
            },
          ],
        },
        includeOtherFields: true,
        options: {},
      },
      id: uuid(),
      name: 'Edit Fields',
      type: 'n8n-nodes-base.set',
      typeVersion: 3.4,
      position: [220, 0],
    },
    {
      parameters: {
        chatId: '5592581003',
        text: '={{ $json.pesan }}',
        additionalFields: {},
      },
      id: uuid(),
      name: 'Kirim ke Telegram',
      type: 'n8n-nodes-base.telegram',
      typeVersion: 1.2,
      position: [440, 0],
      webhookId: uuid(),
      credentials: {
        telegramApi: {
          id: 'yZsy55RjulBFCcaP',
          name: 'Telegram account',
        },
      },
    },
  ],
  connections: {
    'Saat diklik': {
      main: [[{ node: 'Edit Fields', type: 'main', index: 0 }]],
    },
    'Edit Fields': {
      main: [[{ node: 'Kirim ke Telegram', type: 'main', index: 0 }]],
    },
  },
  settings: { executionOrder: 'v1' },
};

fs.writeFileSync(OUTPUT, JSON.stringify([workflow], null, 2), 'utf8');
console.log('Dibuat:', OUTPUT);
console.log('Nodes:', workflow.nodes.map((n) => n.name).join(' -> '));
console.log('Chat Telegram:', workflow.nodes[2].parameters.chatId);
