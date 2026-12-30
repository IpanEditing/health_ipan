// Tahap 3 — Schedule Trigger pada workflow "si-sehat UAS".
// Jalan tiap 10 menit + harian 07:00, ambil data UMKM dari PHP API,
// lalu kirim notifikasi Telegram hanya kalau jumlah "perlu perhatian" berubah.
const fs = require('fs');
const crypto = require('crypto');

const FILE = 'n8n/workflows/si-sehat-uas.json';
const AES_FILE = 'n8n/lib/aes.js';
const API_URL = 'https://health9.site.je/sisehat/api-sisehat/get_umkm.php';
const UA =
  'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36';
const uuid = () => crypto.randomUUID();

// Sumber AES untuk memecahkan tantangan anti-bot InfinityFree.
const aesSrc = fs.readFileSync(AES_FILE, 'utf8');

const wf = JSON.parse(fs.readFileSync(FILE, 'utf8'))[0];

// Hapus node jadwal lama supaya script bisa dijalankan ulang.
const lama = new Set([
  'Jadwal Monitoring',
  'Ambil Data UMKM',
  'Hitung Cookie',
  'Ambil Data UMKM 2',
  'Ringkas Data',
  'Ada yang Perlu Perhatian?',
  'Pesan Monitoring',
  'Kirim Notifikasi Jadwal',
]);
wf.nodes = wf.nodes.filter((n) => !lama.has(n.name));

const node = (name, type, typeVersion, position, parameters, extra = {}) => ({
  parameters,
  id: uuid(),
  name,
  type,
  typeVersion,
  position,
  ...extra,
});

const jadwal = node(
  'Jadwal Monitoring',
  'n8n-nodes-base.scheduleTrigger',
  1.4,
  [-600, -400],
  {
    rule: {
      interval: [
        { field: 'minutes', minutesInterval: 10 },
        { field: 'cronExpression', expression: '0 7 * * *' },
      ],
    },
    misfirePolicy: 'triggerAll',
  }
);

// Pengambilan data dilakukan di Code node memakai fetch().
// HttpRequest node tidak dipakai karena Cookie anti-botnya tidak terkirim.
const ambil = node(
  'Ambil Data UMKM',
  'n8n-nodes-base.code',
  2,
  [-380, -400],
  {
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
  "Referer": "https://health9.site.je/eksplorasi",
};

const minta = (url, headers) =>
  this.helpers.httpRequest({
    method: "GET",
    url,
    headers,
    json: true,
    responseType: "text",
  });

const first = await minta(API_URL, H);
const teksFirst = typeof first === "string" ? first : JSON.stringify(first);
const m = teksFirst.match(/toNumbers\\("([0-9a-f]+)"\\)\\s*,\\s*b=toNumbers\\("([0-9a-f]+)"\\)\\s*,\\s*c=toNumbers\\("([0-9a-f]+)"\\)/);

let teks = first;
if (m) {
  const cookie = "__test=" + toHex(
    slowAES.decrypt(toNumbers(m[3]), 2, toNumbers(m[1]), toNumbers(m[2]))
  );
  teks = await minta(API_URL + "?i=1", { ...H, Cookie: cookie });
}

let rows = [];

// helper httpRequest dengan json:true sudah mengembalikan array.
if (Array.isArray(teks)) {
  rows = teks;
} else if (typeof teks === "string") {
  try {
    const parsed = JSON.parse(teks);
    if (Array.isArray(parsed)) rows = parsed;
  } catch (e) {
    rows = [];
  }
}

return rows.map((r) => ({ json: r }));`,
  }
);

const ringkas = node(
  'Ringkas Data',
  'n8n-nodes-base.code',
  2,
  [-160, -400],
  {
    jsCode: `const staticData = $getWorkflowStaticData('global');

const rows = $input.all().map((i) => i.json || {});
const perlu = rows.filter((r) => {
  const s = String(r.status || '').toLowerCase();
  return (
    s.includes('perlu') ||
    s.includes('prioritas') ||
    s.includes('kurang')
  );
});

const terakhir = staticData.perlu_perhatian_terakhir ?? null;
const berubah = terakhir !== perlu.length;
staticData.perlu_perhatian_terakhir = perlu.length;

return [{
  json: {
    jumlah: rows.length,
    perlu_perhatian: perlu.length,
    berubah: berubah,
    daftar: perlu.slice(0, 3).map(
      (r) => (r.nama_usaha || '-') + ' (' + (r.total_score ?? '-') + ', ' + (r.status || '-') + ')'
    ),
    waktu: new Date().toLocaleString('id-ID', { timeZone: 'Asia/Jakarta' }),
  },
}];`,
  }
);

const cek = node(
  'Ada yang Perlu Perhatian?',
  'n8n-nodes-base.if',
  2.3,
  [60, -400],
  {
    conditions: {
      options: { caseSensitive: true, leftValue: '', typeValidation: 'strict', version: 3 },
      conditions: [
        {
          id: uuid(),
          leftValue: '={{ $json.berubah }}',
          rightValue: '',
          operator: { type: 'boolean', operation: 'true', singleValue: true },
        },
        {
          id: uuid(),
          leftValue: '={{ $json.perlu_perhatian }}',
          rightValue: 1,
          operator: { type: 'number', operation: 'gte', singleValue: true },
        },
      ],
      combinator: 'and',
    },
    options: {},
  }
);

const pesan = '={{ ' + [
  "'⏰ MONITORING KESEHATAN UMKM\\n'",
  "'\\n'",
  "'Waktu           : ' + $json.waktu + '\\n'",
  "'Total UMKM      : ' + $json.jumlah + '\\n'",
  "'Perlu perhatian : ' + $json.perlu_perhatian + '\\n'",
  "'\\n'",
  "'Contoh: ' + $json.daftar.join(', ')",
].join(' + ') + ' }}';

const setPesan = node(
  'Pesan Monitoring',
  'n8n-nodes-base.set',
  3.4,
  [280, -400],
  {
    mode: 'manual',
    assignments: {
      assignments: [{ id: uuid(), name: 'pesan', value: pesan, type: 'string' }],
    },
    includeOtherFields: true,
    options: {},
  }
);

const telegram = node(
  'Kirim Notifikasi Jadwal',
  'n8n-nodes-base.telegram',
  1.2,
  [500, -400],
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

wf.nodes.push(jadwal, ambil, ringkas, cek, setPesan, telegram);

const ke = (name) => ({ node: name, type: 'main', index: 0 });
wf.connections['Jadwal Monitoring'] = { main: [[ke('Ambil Data UMKM')]] };
wf.connections['Ambil Data UMKM'] = { main: [[ke('Ringkas Data')]] };
wf.connections['Ringkas Data'] = { main: [[ke('Ada yang Perlu Perhatian?')]] };
wf.connections['Ada yang Perlu Perhatian?'] = { main: [[ke('Pesan Monitoring')], []] };
wf.connections['Pesan Monitoring'] = { main: [[ke('Kirim Notifikasi Jadwal')]] };

// Bersihkan koneksi lama yang node-nya sudah dihapus.
const namaNode = new Set(wf.nodes.map((n) => n.name));
for (const source of Object.keys(wf.connections)) {
  if (!namaNode.has(source)) {
    delete wf.connections[source];
    continue;
  }
  for (const group of wf.connections[source].main || []) {
    for (let i = group.length - 1; i >= 0; i--) {
      if (!namaNode.has(group[i].node)) group.splice(i, 1);
    }
  }
}

fs.writeFileSync(FILE, JSON.stringify([wf], null, 2), 'utf8');

console.log('Ditambahkan ke:', FILE);
console.log('Jadwal: tiap 10 menit + harian 07:00 (Asia/Jakarta)');
console.log('Nodes baru:', [jadwal, ambil, ringkas, cek, setPesan, telegram].map((n) => n.name).join(' -> '));
