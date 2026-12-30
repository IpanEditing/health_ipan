// Menambah node penyimpanan ke prediksi_log pada dua workflow UAS.
const fs = require('fs');
const crypto = require('crypto');

const AES_FILE = 'n8n/lib/aes.js';
const API_URL = 'https://health9.site.je/sisehat/api-sisehat/save_prediction.php';
const UA =
  'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36';
const uuid = () => crypto.randomUUID();

const aesSrc = fs.readFileSync(AES_FILE, 'utf8');

const buatNode = (nama, payloadCode, position) => ({
  parameters: {
    jsCode: `const AES_SRC = ${JSON.stringify(aesSrc)};
const API_URL = ${JSON.stringify(API_URL)};
const UA = ${JSON.stringify(UA)};

const slowAES = new Function(AES_SRC + "\\nreturn slowAES;")();
const toNumbers = (d) => {
  const out = [];
  d.replace(/(..)/g, (m) => out.push(parseInt(m, 16)));
  return out;
};
const toHex = (d) =>
  d.map((x) => (16 > x ? "0" : "") + x.toString(16)).join("").toLowerCase();

const H = {
  "User-Agent": UA,
  "Accept": "application/json,text/plain,*/*",
  "Origin": "https://health9.site.je",
  "Referer": "https://health9.site.je/beranda",
};

const minta = (opsi) => this.helpers.httpRequest(opsi);

const first = await minta({
  method: "GET",
  url: API_URL,
  headers: H,
  json: false,
  responseType: "text",
});
const teks = typeof first === "string" ? first : JSON.stringify(first);

const m = teks.match(/toNumbers\\("([0-9a-f]+)"\\)\\s*,\\s*b=toNumbers\\("([0-9a-f]+)"\\)\\s*,\\s*c=toNumbers\\("([0-9a-f]+)"\\)/);

let header = { ...H };
if (m) {
  const cookie = "__test=" + toHex(
    slowAES.decrypt(toNumbers(m[3]), 2, toNumbers(m[1]), toNumbers(m[2]))
  );
  header.Cookie = cookie;
}

${payloadCode}

let hasil = null;
try {
  hasil = await minta({
    method: "POST",
    url: API_URL + "?i=1",
    headers: { ...header, "Content-Type": "application/json" },
    body: JSON.stringify(payload),
    json: true,
  });
} catch (e) {
  hasil = { status: "error", message: String(e) };
}

return [{
  json: {
    tersimpan: hasil && hasil.status === "success",
    log_id: hasil && hasil.log_id ? hasil.log_id : null,
    pesan: hasil && hasil.message ? hasil.message : "",
    payload: payload,
  },
}];`,
  },
  id: uuid(),
  name: nama,
  type: 'n8n-nodes-base.code',
  typeVersion: 2,
  position,
});

const fileUtama = 'n8n/workflows/si-sehat-uas.json';
const fileWaktu = 'n8n/workflows/si-sehat-uas-time.json';

const utama = JSON.parse(fs.readFileSync(fileUtama, 'utf8'))[0];
const waktu = JSON.parse(fs.readFileSync(fileWaktu, 'utf8'))[0];

const payloadWebhook = `const src = $input.first().json || {};
const d = src.data || {};
const payload = {
  id_umkm: d.id_umkm || "UMKM_NEW",
  total_skor: d.total_skor || 0,
  status: d.status || "",
  sumber: "webhook",
};`;

const payloadSchedule = `const d = $input.first().json || {};
const payload = {
  id_umkm: "MONITORING",
  total_skor: d.perlu_perhatian || 0,
  status: "RINGKASAN",
  sumber: "schedule",
};`;

const nodeUtama = buatNode('Simpan Log Prediksi', payloadWebhook, [900, 760]);
const nodeWaktu = buatNode('Simpan Log Monitoring', payloadSchedule, [760, -620]);

for (const [wf, nama] of [[utama, 'Simpan Log Prediksi'], [waktu, 'Simpan Log Monitoring']]) {
  wf.nodes = wf.nodes.filter((n) => n.name !== nama);
}

utama.nodes.push(nodeUtama);
waktu.nodes.push(nodeWaktu);

const ke = (name) => ({ node: name, type: 'main', index: 0 });

const cabangUtama = utama.connections['Cek Data Valid'].main[0];
if (!cabangUtama.some((c) => c.node === 'Simpan Log Prediksi')) {
  cabangUtama.push(ke('Simpan Log Prediksi'));
}

const cabangWaktu = waktu.connections['Ada yang Perlu Perhatian?'].main[0];
if (!cabangWaktu.some((c) => c.node === 'Simpan Log Monitoring')) {
  cabangWaktu.push(ke('Simpan Log Monitoring'));
}

fs.writeFileSync(fileUtama, JSON.stringify([utama], null, 2), 'utf8');
fs.writeFileSync(fileWaktu, JSON.stringify([waktu], null, 2), 'utf8');

console.log('Ditambahkan: Simpan Log Prediksi → si-sehat UAS');
console.log('Ditambahkan: Simpan Log Monitoring → si-sehat UAS Time');
