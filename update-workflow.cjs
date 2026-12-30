const fs = require('fs');
const path = 'n8n/workflows/si-sehat.json';
const wf = JSON.parse(fs.readFileSync(path, 'utf8'))[0];

const webhook = wf.nodes.find((n) => n.type === 'n8n-nodes-base.webhook');
const code = wf.nodes.find((n) => n.type === 'n8n-nodes-base.code');

webhook.parameters.options = {
  ...(webhook.parameters.options || {}),
  allowedOrigins:
    'http://localhost:5173,http://localhost:5174,http://localhost:4173,http://localhost:3000,https://health9.site.je,https://www.health9.site.je',
};

code.parameters.jsCode = `// Ambil payload dari Webhook (body) atau langsung json
const inputData = $input.first().json.body ?? $input.first().json;

// 1. Validasi faktor input (skor 1 - 5)
const factors = [
  'sumber_daya',
  'kepemimpinan',
  'lingkungan_kerja',
  'nilai_organisasi',
  'stabilitas',
  'kinerja'
];

let errors = [];
const scores = {};

for (const factor of factors) {
  const raw = inputData[factor];
  const value = Number(raw);

  if (
    raw === undefined ||
    raw === null ||
    raw === '' ||
    !Number.isFinite(value) ||
    value < 1 ||
    value > 5
  ) {
    errors.push(\`\${factor} harus diisi dengan angka antara 1-5\`);
  } else {
    scores[factor] = value;
  }
}

if (errors.length > 0) {
  return {
    json: {
      success: false,
      errors: errors
    }
  };
}

// 2. Hitung Total Skor
const totalSkor = factors.reduce((sum, f) => sum + scores[f], 0);

// 3. Tentukan Status & Rekomendasi Kesehatan UMKM
let status = '';
let label = '';
let rekomendasi = '';
let warna = '';

if (totalSkor >= 25) {
  status = 'SANGAT_SEHAT';
  label = 'Best Practice';
  rekomendasi = 'Pertahankan kinerja! Jadikan UMKM ini sebagai role model.';
  warna = '#10b981';
} else if (totalSkor >= 19) {
  status = 'SEHAT';
  label = 'Perlu Perhatian';
  rekomendasi = 'Kinerja sudah baik. Tingkatkan faktor yang masih di bawah rata-rata.';
  warna = '#f59e0b';
} else if (totalSkor >= 13) {
  status = 'CUKUP_SEHAT';
  label = 'Perlu Intervensi';
  rekomendasi = 'Perlu perbaikan signifikan pada 1-2 faktor kesehatan organisasi.';
  warna = '#ef4444';
} else {
  status = 'KURANG_SEHAT';
  label = 'Prioritas Intervensi';
  rekomendasi = 'Prioritas intervensi! Segera konsultasi dengan pendamping UMKM.';
  warna = '#b91c1c';
}

return {
  json: {
    success: true,
    data: {
      id_umkm: inputData.id_umkm || 'UMKM_NEW',
      total_skor: totalSkor,
      rata_rata: Number((totalSkor / factors.length).toFixed(2)),
      status: status,
      label: label,
      rekomendasi: rekomendasi,
      warna: warna,
      detail_per_faktor: scores
    }
  }
};
`;

fs.writeFileSync(path, JSON.stringify([wf], null, 2), 'utf8');
console.log('updated', path);
console.log('allowedOrigins:', webhook.parameters.options.allowedOrigins);
