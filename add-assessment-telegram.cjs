// Menambah webhook /assessment-saved ke workflow "si-sehat UAS":
// frontend memanggilnya setelah save_assessment.php berhasil, lalu n8n
// mengirim laporan hasil asesmen ke Telegram.
const fs = require('fs');
const crypto = require('crypto');

const FILE = 'n8n/workflows/si-sehat-uas.json';
const uuid = () => crypto.randomUUID();
const ORIGINS =
  'http://localhost:5173,http://localhost:5174,http://localhost:4173,http://localhost:3000,https://health9.site.je,https://www.health9.site.je';

const wf = JSON.parse(fs.readFileSync(FILE, 'utf8'))[0];

const namaLama = new Set([
  'Webhook Asesmen',
  'Susun Pesan Asesmen',
  'Kirim Hasil Asesmen',
]);
wf.nodes = wf.nodes.filter((n) => !namaLama.has(n.name));
for (const k of namaLama) delete wf.connections[k];

const node = (nama, type, typeVersion, position, parameters, extra = {}) => ({
  parameters,
  id: uuid(),
  name: nama,
  type,
  typeVersion,
  position,
  ...extra,
});

const webhook = node(
  'Webhook Asesmen',
  'n8n-nodes-base.webhook',
  2.1,
  [-200, 1100],
  {
    httpMethod: 'POST',
    path: 'assessment-saved',
    responseMode: 'onReceived',
    options: { allowedOrigins: ORIGINS },
  },
  { webhookId: uuid() }
);

const susun = node(
  'Susun Pesan Asesmen',
  'n8n-nodes-base.code',
  2,
  [20, 1100],
  {
    jsCode: `const input = $input.first().json.body ?? $input.first().json;

const factors = Array.isArray(input.factors) ? input.factors : [];
const sorted = [...factors].sort((a, b) => Number(b.score) - Number(a.score));
const tertinggi = sorted[0];
const terendah = sorted[sorted.length - 1];

const nama = input.nama_usaha || input.id_umkm || '-';
const total = input.total ?? 0;
const status = input.status || '-';
const role = input.role || '-';
const tanggal = input.tanggal || new Date().toLocaleString("id-ID", {
  timeZone: "Asia/Jakarta",
});

const saran = terendah
  ? "Fokus perbaiki faktor " + terendah.name + " yang masih menjadi skor terendah."
  : "Lanjutkan pengukuran secara berkala.";

const pesan =
  "📋 LAPORAN HASIL ASESMEN SI-SEHAT\\n" +
  "\\n" +
  "Nama Usaha : " + nama + "\\n" +
  "Skor       : " + total + "/100\\n" +
  "Status     : " + status + "\\n" +
  "Peran      : " + role + "\\n" +
  "\\n" +
  "RINGKASAN ANALISIS\\n" +
  "Skor tertinggi: " + (tertinggi ? tertinggi.name + " (" + tertinggi.score + ")" : "-") + "\\n" +
  "Skor terendah : " + (terendah ? terendah.name + " (" + terendah.score + ")" : "-") + "\\n" +
  "\\n" +
  "REKOMENDASI PENGEMBANGAN\\n" +
  "1. " + saran + "\\n" +
  "2. Pertahankan faktor dengan skor tertinggi.\\n" +
  "3. Ulangi asesmen secara berkala untuk melihat progres.\\n" +
  "\\n" +
  "Waktu: " + tanggal + "\\n" +
  "\\n" +
  "Notifikasi otomatis - SI SEHAT";

return [{ json: { pesan } }];`,
  }
);

const telegram = node(
  'Kirim Hasil Asesmen',
  'n8n-nodes-base.telegram',
  1.2,
  [260, 1100],
  {
    chatId: '5592581003',
    text: '={{ $json.pesan }}',
    additionalFields: {},
  },
  {
    webhookId: uuid(),
    credentials: {
      telegramApi: { id: 'yZsy55RjulBFCcaP', name: 'Telegram account' },
    },
  }
);

wf.nodes.push(webhook, susun, telegram);

const ke = (name) => ({ node: name, type: 'main', index: 0 });
wf.connections['Webhook Asesmen'] = { main: [[ke('Susun Pesan Asesmen')]] };
wf.connections['Susun Pesan Asesmen'] = { main: [[ke('Kirim Hasil Asesmen')]] };

fs.writeFileSync(FILE, JSON.stringify([wf], null, 2), 'utf8');
console.log('Ditambahkan: Webhook Asesmen -> Susun Pesan -> Kirim ke Telegram');
