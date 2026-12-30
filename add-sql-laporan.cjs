// Menambah cabang laporan SQL harian 07:00 ke workflow "si-sehat UAS Time".
const fs = require('fs');
const crypto = require('crypto');

const FILE = 'n8n/workflows/si-sehat-uas-time.json';
const AES_FILE = 'n8n/lib/aes.js';
const API_URL = 'https://health9.site.je/sisehat/api-sisehat/get_laporan.php';
const UA =
  'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36';
const uuid = () => crypto.randomUUID();

const aesSrc = fs.readFileSync(AES_FILE, 'utf8');
const wf = JSON.parse(fs.readFileSync(FILE, 'utf8'))[0];

const lama = new Set(['Laporan SQL 07:00', 'Ada Laporan?', 'Kirim Laporan SQL']);
wf.nodes = wf.nodes.filter((n) => !lama.has(n.name));

const node = (nama, type, typeVersion, position, parameters, extra = {}) => ({
  parameters,
  id: uuid(),
  name: nama,
  type,
  typeVersion,
  position,
  ...extra,
});

const laporan = node(
  'Laporan SQL 07:00',
  'n8n-nodes-base.code',
  2,
  [200, -940],
  {
    jsCode: `const jam = new Intl.DateTimeFormat("en-GB", {
  timeZone: "Asia/Jakarta",
  hour: "2-digit",
  hour12: false,
}).format(new Date());

// Cabang ini hanya jalan pukul 07:00 WIB.
if (jam !== "07") return [];

const AES_SRC = ${JSON.stringify(aesSrc)};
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

const first = await this.helpers.httpRequest({
  method: "GET",
  url: API_URL,
  headers: H,
  json: false,
  responseType: "text",
});
const teks = typeof first === "string" ? first : JSON.stringify(first);
const m = teks.match(/toNumbers\\("([0-9a-f]+)"\\)\\s*,\\s*b=toNumbers\\("([0-9a-f]+)"\\)\\s*,\\s*c=toNumbers\\("([0-9a-f]+)"\\)/);

const header = { ...H };
if (m) {
  header.Cookie = "__test=" + toHex(
    slowAES.decrypt(toNumbers(m[3]), 2, toNumbers(m[1]), toNumbers(m[2]))
  );
}

let hasil = null;
try {
  hasil = await this.helpers.httpRequest({
    method: "GET",
    url: API_URL + "?i=1",
    headers: header,
    json: true,
  });
} catch (e) {
  hasil = null;
}

if (!hasil || hasil.status !== "success") {
  return [{ json: { pesan: "⚠️ Laporan SQL gagal diambil." } }];
}

const baris = (arr, fn) => (arr || []).slice(0, 5).map(fn).join("\\n") || "-";

const pesan =
  "📊 LAPORAN SQL HARIAN (07.00 WIB)\\n" +
  "\\n" +
  "Rata-rata per kategori:\\n" +
  baris(hasil.per_kategori, (r) =>
    "• " + r.kategori + ": " + r.rata_skor + " (" + r.jumlah_asesmen + " asesmen)"
  ) +
  "\\n\\n" +
  "Prediksi per sumber:\\n" +
  baris(hasil.per_sumber, (r) =>
    "• " + r.sumber + ": " + r.jumlah_prediksi + " (rata " + r.rata_skor + ")"
  ) +
  "\\n\\n" +
  "Asesmen terbaik:\\n" +
  baris(hasil.teratas, (r) =>
    "• " + r.nama_usaha + ": " + r.total_score + " (" + r.status + ")"
  ) +
  "\\n\\n" +
  "UMKM tanpa asesmen:\\n" +
  baris(hasil.tanpa_asesmen, (r) => "• " + r.nama_usaha + " (" + r.kategori + ")");

return [{ json: { pesan } }];`,
  }
);

const cek = node(
  'Ada Laporan?',
  'n8n-nodes-base.if',
  2.3,
  [420, -940],
  {
    conditions: {
      options: {
        caseSensitive: true,
        leftValue: '',
        typeValidation: 'strict',
        version: 3,
      },
      conditions: [
        {
          id: uuid(),
          leftValue: '={{ $json.pesan }}',
          rightValue: '',
          operator: {
            type: 'string',
            operation: 'notEmpty',
            singleValue: true,
          },
        },
      ],
      combinator: 'and',
    },
    options: {},
  }
);

const telegram = node(
  'Kirim Laporan SQL',
  'n8n-nodes-base.telegram',
  1.2,
  [640, -940],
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

wf.nodes.push(laporan, cek, telegram);

const ke = (name) => ({ node: name, type: 'main', index: 0 });

const jadwal = wf.connections['Jadwal Monitoring'].main[0];
if (!jadwal.some((c) => c.node === 'Laporan SQL 07:00')) {
  jadwal.push(ke('Laporan SQL 07:00'));
}

wf.connections['Laporan SQL 07:00'] = { main: [[ke('Ada Laporan?')]] };
wf.connections['Ada Laporan?'] = {
  main: [[ke('Kirim Laporan SQL')], []],
};

fs.writeFileSync(FILE, JSON.stringify([wf], null, 2), 'utf8');

console.log('Ditambahkan ke si-sehat UAS Time:');
console.log('  Jadwal → Laporan SQL 07:00 → Ada Laporan? → Kirim Laporan SQL');
