// Menambahkan node If-Else + Telegram ke workflow "si-sehat".
// Output: n8n/workflows/si-sehat.json (sumber) dan file untuk import ke Docker.
const fs = require('fs');
const crypto = require('crypto');

const SUMBER = 'n8n/workflows/si-sehat.json';
const IMPORT = 'n8n/workflows/si-sehat-import.json';

const wf = JSON.parse(fs.readFileSync(SUMBER, 'utf8'))[0];
const uuid = () => crypto.randomUUID();

const node = (name, type, typeVersion, position, parameters, extra = {}) => ({
  parameters,
  id: uuid(),
  name,
  type,
  typeVersion,
  position,
  ...extra,
});

const kondisiBoolean = (id, leftValue, operation) => ({
  conditions: {
    options: { caseSensitive: true, leftValue: '', typeValidation: 'strict', version: 3 },
    conditions: [
      {
        id,
        leftValue,
        rightValue: '',
        operator: { type: 'boolean', operation, singleValue: true },
      },
    ],
    combinator: 'and',
  },
  options: {},
});

const kondisiAngka = (id, leftValue, rightValue, operation) => ({
  conditions: {
    options: { caseSensitive: true, leftValue: '', typeValidation: 'strict', version: 3 },
    conditions: [
      {
        id,
        leftValue,
        rightValue,
        operator: { type: 'number', operation, singleValue: true },
      },
    ],
    combinator: 'and',
  },
  options: {},
});

const setPesan = (name, kategori, position) =>
  node(name, 'n8n-nodes-base.set', 3.4, position, {
    mode: 'manual',
    assignments: {
      assignments: [
        {
          id: uuid(),
          name: 'pesan_kategori',
          value: kategori,
          type: 'string',
        },
      ],
    },
    includeOtherFields: true,
    options: {},
  });

const pesanTelegram =
  '={{ ' +
  [
    "'🏥 PREDIKSI KESEHATAN UMKM\\n'",
    "'\\n'",
    "'UMKM     : ' + $json.data.id_umkm.replace(/_/g, \" \") + '\\n'",
    "'Skor     : ' + $json.data.total_skor + '/30 (rata-rata ' + $json.data.rata_rata + ')\\n'",
    "'Status   : ' + $json.data.status.replace(/_/g, \" \") + ' — ' + $json.data.label + '\\n'",
    "'Kategori : ' + $json.pesan_kategori + '\\n'",
    "'\\n'",
    "'Rekomendasi: ' + $json.data.rekomendasi",
  ].join(' + ') +
  ' }}';

// --- Nodes baru ---
const cekValid = node(
  'Cek Data Valid',
  'n8n-nodes-base.if',
  2.3,
  [672, 200],
  kondisiBoolean(uuid(), '={{ $json.success }}', 'true')
);

const cekSangat = node(
  'Cek Sangat Sehat',
  'n8n-nodes-base.if',
  2.3,
  [896, 100],
  kondisiAngka(uuid(), '={{ $json.data.total_skor }}', 25, 'gte')
);

const cekSehat = node(
  'Cek Sehat',
  'n8n-nodes-base.if',
  2.3,
  [1120, 240],
  kondisiAngka(uuid(), '={{ $json.data.total_skor }}', 19, 'gte')
);

const cekCukup = node(
  'Cek Cukup Sehat',
  'n8n-nodes-base.if',
  2.3,
  [1344, 380],
  kondisiAngka(uuid(), '={{ $json.data.total_skor }}', 13, 'gte')
);

const pesanSangat = setPesan('Pesan Sangat Sehat', '🏆 Best Practice — pertahankan kinerja UMKM.', [1120, 0]);
const pesanSehat = setPesan('Pesan Sehat', '✅ Sehat — tingkatkan faktor yang masih di bawah rata-rata.', [1344, 160]);
const pesanCukup = setPesan('Pesan Cukup Sehat', '⚠️ Cukup Sehat — perlu perbaikan pada 1-2 faktor.', [1568, 300]);
const pesanKurang = setPesan('Pesan Kurang Sehat', '🚨 Prioritas intervensi — segera konsultasi dengan pendamping UMKM.', [1568, 520]);

const telegram = node(
  'Kirim ke Telegram',
  'n8n-nodes-base.telegram',
  1.2,
  [1800, 300],
  {
    chatId: '5592581003',
    text: pesanTelegram,
    additionalFields: {},
  },
  {
    webhookId: uuid(),
    credentials: {
      telegramApi: { id: 'yZsy55RjulBFCcaP', name: 'Telegram account' },
    },
  }
);

// Hapus node lama hasil percobaan supaya tidak dobel saat script dijalankan ulang.
const namaBaru = new Set([
  'Cek Data Valid', 'Cek Sangat Sehat', 'Cek Sehat', 'Cek Cukup Sehat',
  'Pesan Sangat Sehat', 'Pesan Sehat', 'Pesan Cukup Sehat', 'Pesan Kurang Sehat',
  'Kirim ke Telegram',
]);
wf.nodes = wf.nodes.filter((n) => !namaBaru.has(n.name));
wf.nodes.push(cekValid, cekSangat, cekSehat, cekCukup, pesanSangat, pesanSehat, pesanCukup, pesanKurang, telegram);

const ke = (name, index = 0) => ({ node: name, type: 'main', index });

wf.connections = {
  Webhook: { main: [[ke('Code in JavaScript')]] },
  'Code in JavaScript': { main: [[ke('Respond to Webhook'), ke('Cek Data Valid')]] },
  'Cek Data Valid': { main: [[ke('Cek Sangat Sehat')], []] },
  'Cek Sangat Sehat': { main: [[ke('Pesan Sangat Sehat')], [ke('Cek Sehat')]] },
  'Cek Sehat': { main: [[ke('Pesan Sehat')], [ke('Cek Cukup Sehat')]] },
  'Cek Cukup Sehat': { main: [[ke('Pesan Cukup Sehat')], [ke('Pesan Kurang Sehat')]] },
  'Pesan Sangat Sehat': { main: [[ke('Kirim ke Telegram')]] },
  'Pesan Sehat': { main: [[ke('Kirim ke Telegram')]] },
  'Pesan Cukup Sehat': { main: [[ke('Kirim ke Telegram')]] },
  'Pesan Kurang Sehat': { main: [[ke('Kirim ke Telegram')]] },
};

const hasil = JSON.stringify([wf], null, 2);
fs.writeFileSync(SUMBER, hasil, 'utf8');
fs.writeFileSync(IMPORT, JSON.stringify(wf, null, 2), 'utf8');

console.log('Updated:', SUMBER);
console.log('Import file:', IMPORT);
console.log('Nodes:', wf.nodes.map((n) => n.name).join(' -> '));
