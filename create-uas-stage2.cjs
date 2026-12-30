// Tahap 2 — workflow "si-sehat UAS":
// Webhook /predict-uas → Code → Respond (200 / 400) + If-Else → Telegram
// Logika disalin dari workflow "si-sehat" yang sudah teruji.
const fs = require('fs');
const crypto = require('crypto');

const SUMBER = 'n8n/workflows/si-sehat.json';
const OUTPUT = 'n8n/workflows/si-sehat-uas.json';
const uuid = () => crypto.randomUUID();

const sumber = JSON.parse(fs.readFileSync(SUMBER, 'utf8'))[0];
const wf = JSON.parse(JSON.stringify(sumber));

wf.id = 'RFpJTkVe7rCQ1vXQ';
wf.name = 'si-sehat UAS';
wf.active = true;
wf.isArchived = false;

// ID node dibuat baru agar tidak bentrok dengan workflow lain.
for (const node of wf.nodes) {
  node.id = uuid();
  if (node.webhookId) node.webhookId = uuid();
  if (node.type === 'n8n-nodes-base.webhook') {
    node.parameters.path = 'predict-uas';
    node.parameters.httpMethod = 'POST';
  }
}

// Balasan khusus untuk input tidak valid (HTTP 400).
const respondError = {
  parameters: {
    respondWith: 'json',
    options: {
      responseCode: 400,
    },
  },
  id: uuid(),
  name: 'Respond Error',
  type: 'n8n-nodes-base.respondToWebhook',
  typeVersion: 1.5,
  position: [700, 460],
};

wf.nodes.push(respondError);

// Balasan 200 tidak dipanggil langsung dari Code, supaya input invalid
// tidak ikut terbalas 200 lebih dulu.
wf.connections['Code in JavaScript'] = {
  main: [[{ node: 'Cek Data Valid', type: 'main', index: 0 }]],
};

// true  → balas 200 + lanjut ke kategori (Telegram)
// false → balas 400
wf.connections['Cek Data Valid'] = {
  main: [
    [
      { node: 'Respond to Webhook', type: 'main', index: 0 },
      { node: 'Cek Sangat Sehat', type: 'main', index: 0 },
    ],
    [{ node: 'Respond Error', type: 'main', index: 0 }],
  ],
};

fs.writeFileSync(OUTPUT, JSON.stringify([wf], null, 2), 'utf8');

console.log('Dibuat:', OUTPUT);
console.log('Webhook: POST /webhook/predict-uas');
console.log('Nodes:');
for (const n of wf.nodes) console.log(' -', n.name, '|', n.type);
