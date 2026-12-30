// Dipakai scripts/start-n8n-tunnel.ps1 untuk menguji webhook dari dalam container.
// Cara: node tunnel-check.cjs https://xxx.trycloudflare.com/webhook/predict
const url = process.argv[2];

if (!url) {
  console.log('ERR URL tidak diberikan');
  process.exit(1);
}

const body = JSON.stringify({
  id_umkm: 'TUNNEL-CHECK',
  sumber_daya: 3,
  kepemimpinan: 3,
  lingkungan_kerja: 3,
  nilai_organisasi: 3,
  stabilitas: 3,
  kinerja: 3,
});

fetch(url, {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
    Origin: 'https://health9.site.je',
  },
  body,
})
  .then(async (r) => {
    console.log('HTTP ' + r.status);
    console.log((await r.text()).slice(0, 200));
  })
  .catch((e) => {
    console.log('ERR ' + e.message);
    process.exit(1);
  });
