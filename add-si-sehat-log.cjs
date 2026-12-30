// Menambah node "Simpan Log Prediksi" ke workflow produksi "si-sehat".
// Node disalin dari si-sehat UAS supaya logikanya identik.
const fs = require('fs');
const crypto = require('crypto');

const PRODUKSI = 'n8n/workflows/si-sehat.json';
const SUMBER = 'n8n/workflows/si-sehat-uas.json';
const uuid = () => crypto.randomUUID();

const wf = JSON.parse(fs.readFileSync(PRODUKSI, 'utf8'))[0];
const uas = JSON.parse(fs.readFileSync(SUMBER, 'utf8'))[0];

const referensi = uas.nodes.find((n) => n.name === 'Simpan Log Prediksi');
if (!referensi) {
  throw new Error('Node referensi belum ada. Jalankan add-prediksi-log.cjs dulu.');
}

const nodeBaru = JSON.parse(JSON.stringify(referensi));
nodeBaru.id = uuid();
nodeBaru.name = 'Simpan Log Prediksi';
nodeBaru.position = [700, 620];

wf.nodes = wf.nodes.filter((n) => n.name !== 'Simpan Log Prediksi');
wf.nodes.push(nodeBaru);

const cabang = wf.connections['Cek Data Valid'].main[0];
if (!cabang.some((c) => c.node === 'Simpan Log Prediksi')) {
  cabang.push({ node: 'Simpan Log Prediksi', type: 'main', index: 0 });
}

fs.writeFileSync(PRODUKSI, JSON.stringify([wf], null, 2), 'utf8');

console.log('Ditambahkan ke si-sehat:', nodeBaru.name);
console.log('Nodes sekarang:', wf.nodes.map((n) => n.name).join(' -> '));
