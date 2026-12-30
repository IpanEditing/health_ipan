# 🔗 Panduan Webhook n8n (Docker) — Health Analytics Suite

Dokumen ini menjawab tiga hal:

1. Apakah rekomendasi pada `TUTOR A MINGGU 1-1.docx` sudah diterapkan?
2. Bagaimana langkah webhook n8n di Docker?
3. Apa saja yang masih perlu di-setting (dan sudah di-setting di repo ini)?

---

## 1. Status: Sudah Sampai Mana?

Materi docx merekomendasikan **Webhook Trigger** sebagai trigger utama, dengan alur:

```
Frontend → POST /webhook/predict → validasi → hitung skor → status → Respond to Webhook
```

Kondisi saat ini:

| Bagian | Status | Keterangan |
|---|---|---|
| Workflow n8n `si-sehat` | ✅ Sudah ada & aktif | Webhook → Code → Respond + If-Else → Telegram |
| Validasi 6 faktor 1–5 | ✅ Sudah | Diperketat: string/NaN sekarang ditolak |
| Perhitungan total & status | ✅ Sudah | Threshold 25 / 19 / 13 |
| If-Else logika prediksi | ✅ Sudah | 4 cabang: SANGAT_SEHAT / SEHAT / CUKUP_SEHAT / KURANG_SEHAT |
| Notifikasi Telegram | ✅ Sudah | Hasil prediksi juga dikirim ke chat `5592581003` |
| CORS webhook | ✅ Sudah dibatasi | Hanya origin aplikasi (bukan `*` lagi) |
| n8n jalan di Docker | ✅ Sudah | Compose `docker-compose.n8n.yml`, healthcheck aktif |
| Integrasi ke frontend React | ✅ Baru ditambahkan | Halaman `/prediksi` + `src/service/n8n.js` |
| URL webhook untuk produksi | ✅ Quick Tunnel aktif | `scripts/start-n8n-tunnel.ps1` → HTTPS `trycloudflare.com` |
| `predict.php` (PHP) | ⚠️ Legacy | Tidak dipakai frontend; prediksi sekarang lewat n8n |
| Workflow `si-sehat UAS` | ✅ Tahap 1–2 selesai | `Manual → Set → Telegram` + `Webhook /predict-uas → If-Else → Telegram` |
| Workflow `si-sehat UAS Time` | ✅ Tahap 3 dipisah | `Schedule 10 menit + 07:00 → ambil data → IF → Telegram` |

**Kesimpulan:** sisi n8n dan integrasi frontend sudah diterapkan. Yang belum adalah
**URL publik HTTPS** agar webhook bisa dipanggil dari situs yang sudah di-hosting.

---

## 2. Arsitektur yang Dipakai

```
┌──────────────┐   POST /api-sisehat/*.php   ┌────────────────────┐
│  React SPA   │ ──────────────────────────► │ PHP API (Infinity) │
│ health9.site │                             │ auth, profil,      │
│              │                             │ asesmen, data UMKM │
└──────┬───────┘                             └────────────────────┘
       │
       │ POST /webhook/predict (JSON 6 faktor)
       ▼
┌──────────────────────────────────────────────────────────────┐
│ n8n (Docker) — workflow "si-sehat"                           │
│  Webhook → Code (validasi + hitung) → Respond to Webhook     │
│              │                                               │
│              └→ If-Else (4 kategori) → Set pesan → Telegram  │
└──────────────────────────────────────────────────────────────┘
```

PHP tetap menangani autentikasi, profil, dan penyimpanan asesmen.
n8n hanya menangani **prediksi** (sesuai rekomendasi docx).

Hasil prediksi muncul di **dua tempat sekaligus**:

1. Langsung di halaman `/prediksi` (lewat `Respond to Webhook`)
2. Pesan Telegram (lewat cabang If-Else → `Kirim ke Telegram`)

Cabang Telegram berjalan paralel, jadi tidak memperlambat jawaban website.

Detail node Telegram:

| Pengaturan | Nilai |
|---|---|
| Node | `Kirim ke Telegram` (`n8n-nodes-base.telegram`, v1.2) |
| Kredensial | `Telegram account` (`yZsy55RjulBFCcaP`) — sudah tersimpan di n8n |
| Chat ID | `5592581003` |
| Isi pesan | Nama UMKM, skor, rata-rata, status, kategori If-Else, rekomendasi |

Cabang If-Else memakai threshold yang sama dengan `Code in JavaScript`:

| Total skor | Status | Kategori pesan |
|---|---|---|
| 25–30 | `SANGAT_SEHAT` | 🏆 Best Practice |
| 19–24 | `SEHAT` | ✅ Sehat |
| 13–18 | `CUKUP_SEHAT` | ⚠️ Cukup Sehat |
| < 13 | `KURANG_SEHAT` | 🚨 Prioritas intervensi |

---

## 3. Kontrak API Webhook

**Endpoint (lokal):** `http://localhost:5678/webhook/predict`

**Request:**

```json
{
  "id_umkm": "UMKM001",
  "sumber_daya": 4,
  "kepemimpinan": 5,
  "lingkungan_kerja": 4,
  "nilai_organisasi": 3,
  "stabilitas": 4,
  "kinerja": 5
}
```

Semua 6 faktor wajib angka **1–5**.

**Response sukses:**

```json
{
  "success": true,
  "data": {
    "id_umkm": "UMKM001",
    "total_skor": 25,
    "rata_rata": 4.17,
    "status": "SANGAT_SEHAT",
    "label": "Best Practice",
    "rekomendasi": "Pertahankan kinerja! ...",
    "warna": "#10b981",
    "detail_per_faktor": {
      "sumber_daya": 4,
      "kepemimpinan": 5,
      "lingkungan_kerja": 4,
      "nilai_organisasi": 3,
      "stabilitas": 4,
      "kinerja": 5
    }
  }
}
```

**Response gagal validasi:**

```json
{
  "success": false,
  "errors": ["sumber_daya harus diisi dengan angka antara 1-5"]
}
```

**Threshold status:**

| Total skor | Status | Label |
|---|---|---|
| ≥ 25 | `SANGAT_SEHAT` | Best Practice |
| 19–24 | `SEHAT` | Perlu Perhatian |
| 13–18 | `CUKUP_SEHAT` | Perlu Intervensi |
| ≤ 12 | `KURANG_SEHAT` | Prioritas Intervensi |

---

## 4. Menjalankan n8n di Docker

File: `docker-compose.n8n.yml`

```bash
# start
docker compose -f docker-compose.n8n.yml up -d

# cek status & log
docker compose -f docker-compose.n8n.yml ps
docker compose -f docker-compose.n8n.yml logs -f n8n

# stop
docker compose -f docker-compose.n8n.yml down
```

Buka editor: **http://localhost:5678**

Konfigurasi penting:

| Env | Nilai lokal | Untuk produksi |
|---|---|---|
| `N8N_HOST` | `localhost` | domain tunnel |
| `N8N_PROTOCOL` | `http` | `https` |
| `WEBHOOK_URL` | `http://localhost:5678/` | `https://domain-tunnel/` |
| `GENERIC_TIMEZONE` | `Asia/Jakarta` | sama |
| `N8N_SECURE_COOKIE` | `false` | `true` (wajib HTTPS) |

Data n8n disimpan di `%USERPROFILE%\.n8n` (bind mount), jadi workflow dan
credential lama tetap ada.

> Catatan: container lama bernama `n8n` sudah diganti dengan versi Compose ini,
> dan container duplikat `sisehat-n8n` (dari project `sisehat-main`) dihentikan
> agar tidak bentrok di port 5678. Jika nanti menjalankan
> `docker compose up` di `C:\xampp\htdocs\sisehat-main`, hapus dulu service
> `n8n` di sana supaya duplikat tidak hidup lagi.

---

## 5. Mengubah / Meng-import Workflow

Workflow yang dipakai: **`si-sehat`** (`8xuFCvHVaS6umrrt`), sudah aktif.

Backup dan sumber versi ada di:

- `n8n/backup/all-workflows-2026-11-24.json`
- `n8n/workflows/si-sehat.json`

### Cara paling aman (dipakai sekarang)

Perintah `import:workflow` sering **tidak mengganti versi yang sedang aktif**
pada n8n standalone. Gunakan skrip ini saja:

```powershell
powershell -ExecutionPolicy Bypass -File n8n\apply-workflow.ps1
```

Skrip di atas akan:

1. menghentikan n8n sebentar,
2. menyalin database n8n keluar container,
3. menulis `n8n/workflows/si-sehat.json` sebagai versi aktif baru,
4. mengembalikan database + memperbaiki ownership file,
5. menyalakan dan me-restart n8n supaya webhook didaftarkan ulang,
6. menguji webhook otomatis.

### Membuat ulang file workflow

Kalau ingin mengubah node If-Else / pesan Telegram, sunting lalu jalankan:

```bash
node n8n\add-if-telegram.cjs
powershell -ExecutionPolicy Bypass -File n8n\apply-workflow.ps1
```

> Jangan menjalankan `import:workflow` untuk workflow ini — versi lama bisa
> kembali muncul saat n8n di-restart.

Kalau muncul error *"Connection source/target does not reference an existing
node"*, jalankan:

```bash
python n8n\clean-orphan-connections.py
powershell -ExecutionPolicy Bypass -File n8n\apply-uas-split.ps1
```

Itu membersihkan koneksi yang tertinggal setelah node dihapus.

### Workflow `si-sehat UAS` (tugas UAS)

Generator dan pemasangnya:

```bash
node n8n\create-uas-stage1.cjs        # Manual → Set → Telegram
node n8n\create-uas-stage2.cjs        # + Webhook /predict-uas
node n8n\add-uas-schedule.cjs         # + Schedule 10 menit & 07:00
python n8n\split-uas-time.py          # pisahkan jadwal ke workflow sendiri
powershell -ExecutionPolicy Bypass -File n8n\apply-uas-split.ps1
```

Tahap 3 sekarang **ada di workflow terpisah** `si-sehat UAS Time`
(`e9c7b1a4-5d2f-4a83-b6c0-8f1e2d3a4c57`), bukan lagi di `si-sehat UAS`.

Tahap 3 (Schedule) berisi:

```
Jadwal Monitoring (tiap 10 menit + 07:00 Asia/Jakarta)
   ↓
Ambil Data UMKM (Code node: pecahkan anti-bot InfinityFree)
   ↓
Ringkas Data (hitung jumlah & yang "Perlu Perhatian")
   ↓
IF "Ada yang Perlu Perhatian?"
   ├─ true  → Pesan Monitoring → Kirim Notifikasi Jadwal (Telegram)
   └─ false → selesai
```

Notifikasi hanya dikirim saat **jumlah UMKM perlu-perhatian berubah**, supaya
tidak mengirim pesan tiap 10 menit terus-menerus.

File pendukung: `n8n/lib/aes.js` dipakai Code node untuk menghitung cookie
`__test` dari tantangan anti-bot InfinityFree.

### Penyimpanan ke `prediksi_log`

Generator: `node n8n\add-prediksi-log.cjs`, lalu
`powershell -ExecutionPolicy Bypass -File n8n\apply-uas-split.ps1`.

Dua node ditambahkan:

- `Simpan Log Prediksi` di `si-sehat UAS` → `sumber = webhook`
- `Simpan Log Monitoring` di `si-sehat UAS Time` → `sumber = schedule`

Keduanya memanggil `save_prediction.php` lewat Code node (anti-bot ditangani
seperti di atas). Endpoint PHP dan tabel SQL ada di:

- `htdocs/sisehat/api-sisehat/save_prediction.php`
- `htdocs/sisehat/api-sisehat/get_prediksi_log.php`
- `htdocs/sisehat/api-sisehat/prediksi_log.sql`

**Wajib di server:** import `prediksi_log.sql` dulu, lalu upload dua file PHP itu.
Sebelum itu, node hanya akan mencatat `tersimpan: false`.

### Notifikasi Telegram setelah asesmen disimpan

Generator: `node n8n\add-assessment-telegram.cjs`.

Workflow `si-sehat UAS` punya webhook kedua:

```
POST /webhook/assessment-saved
   → Susun Pesan Asesmen
   → Kirim Hasil Asesmen (Telegram)
```

Frontend `src/pages/asesmen.jsx` memanggil webhook ini setelah
`save_assessment.php` berhasil, tanpa menahan navigasi ke halaman hasil.
Isi pesan: nama usaha, skor, status, peran, faktor tertinggi/terendah,
rekomendasi, dan waktu.

Workflow `si-sehat UAS Time` juga menyertakan **Asesmen terbaik** pada laporan
SQL harian pukul 07:00 (generator: `node n8n\add-sql-laporan.cjs`).

Workflow produksi `si-sehat` juga sudah punya node `Simpan Log Prediksi`
(generator: `node n8n\add-si-sehat-log.cjs`), jadi prediksi dari website
`/prediksi` ikut masuk tabel `prediksi_log`.

### Query SQL (KB-4 / JS-6)

File bukti: `sql/jobsheet6.sql` berisi 6 query:

| Query | Materi |
|---|---|
| T1 | `SELECT`, `WHERE`, `ORDER BY`, `LIMIT` |
| T2 | `CASE` — angka jadi label status |
| T3 | `INNER JOIN` tiga tabel |
| T4 | `LEFT JOIN` — UMKM tanpa asesmen |
| T5 | `GROUP BY` + `COUNT/AVG/MIN/MAX` + `HAVING` |
| T6 | `GROUP BY` pada `prediksi_log` per sumber |

Query T1, T4, T5, dan T6 dijalankan lewat endpoint
`htdocs/sisehat/api-sisehat/get_laporan.php`.

Di `si-sehat UAS Time`, cabang `Laporan SQL 07:00` memanggil endpoint itu
**hanya pukul 07:00 WIB**, lalu mengirim ringkasan ke Telegram lewat
`Ada Laporan? → Kirim Laporan SQL`.

Generator: `node n8n\add-sql-laporan.cjs`.

> `get_laporan.php` wajib di-upload ke server. Sebelum itu, laporan 07:00
> hanya akan menampilkan pesan gagal.

---

## 6. Integrasi Frontend

File baru:

- `src/service/n8n.js` — `predictUmkm()`, `PREDICTION_FACTORS`, `mapAssessmentToPrediction()`
- `src/pages/prediksi.jsx` — halaman form 6 faktor + hasil
- Route `/prediksi` dan menu **Prediksi** di navbar

### Mengatur URL webhook

Prioritas:

1. `localStorage.n8nWebhookUrl` (bisa diubah tanpa build ulang)
2. `VITE_N8N_WEBHOOK_URL` dari `.env`
3. Default `http://localhost:5678/webhook/predict`

Development:

```bash
# .env.local (opsional, default sudah localhost)
VITE_N8N_WEBHOOK_URL=http://localhost:5678/webhook/predict
npm run dev
```

Produksi:

```bash
# .env.production
VITE_N8N_WEBHOOK_URL=https://domain-n8n-anda.com/webhook/predict

npm run build
```

Tanpa build ulang (mis. URL tunnel berubah), buka Console browser di situs:

```js
localStorage.setItem("n8nWebhookUrl", "https://xxx.trycloudflare.com/webhook/predict");
location.reload();
```

Untuk menghapus override:

```js
localStorage.removeItem("n8nWebhookUrl");
```

---

## 7. Agar Webhook Bisa Diakses dari Situs Produksi

Situs `https://health9.site.je` **tidak bisa** memanggil
`http://localhost:5678` (mixed content + localhost hanya ada di komputer Anda).
Butuh URL HTTPS publik.

### Opsi A — Cloudflare Quick Tunnel (paling cepat, untuk demo)

**Status saat ini: AKTIF.** Container `n8n-quick-tunnel` berjalan dan
meneruskan `https://<acak>.trycloudflare.com` → `http://n8n:5678`.

Cara paling mudah (sudah disediakan skrip):

```powershell
# nyalakan tunnel + tulis .env.production
powershell -ExecutionPolicy Bypass -File scripts\start-n8n-tunnel.ps1

# sekalian build ulang dist/
powershell -ExecutionPolicy Bypass -File scripts\start-n8n-tunnel.ps1 -Build
```

Skrip akan:

1. memastikan container `n8n` hidup,
2. membuat container `n8n-quick-tunnel`,
3. menunggu dan mencetak URL `https://xxxx.trycloudflare.com`,
4. menulis `VITE_N8N_WEBHOOK_URL` ke `.env.production`,
5. menguji webhook, dan (dengan `-Build`) menjalankan `npm run build`.

Manual, jika ingin tanpa skrip:

```bash
docker run -d --restart unless-stopped --network health-n8n_default \
  --name n8n-quick-tunnel cloudflare/cloudflared:latest \
  tunnel --no-autoupdate --url http://n8n:5678

docker logs n8n-quick-tunnel
```

Ambil URL `https://xxxx.trycloudflare.com` dari log, lalu:

```bash
# .env.production
VITE_N8N_WEBHOOK_URL=https://xxxx.trycloudflare.com/webhook/predict
npm run build
```

Lalu upload ulang `dist/`.

Kekurangan:

- URL berubah setiap tunnel dijalankan ulang → jalankan skrip + build ulang,
  atau set `localStorage.n8nWebhookUrl` di browser untuk uji cepat tanpa build.
- Editor n8n ikut terekspos ke internet (tetap butuh login owner; pakai
  password kuat dan jangan bagikan URL editor).

### Opsi B — Named Tunnel (URL tetap)

1. Buat tunnel di Cloudflare Zero Trust, salin token.
2. Isi `.env`:

```bash
CLOUDFLARE_TUNNEL_TOKEN=xxxxxxxx
N8N_HOST=n8n.domain-anda.com
N8N_PROTOCOL=https
N8N_WEBHOOK_URL=https://n8n.domain-anda.com/
```

3. Jalankan:

```bash
docker compose -f docker-compose.n8n.yml --profile tunnel up -d
```

### Opsi C — VPS + reverse proxy (paling stabil)

Deploy n8n di VPS, pasang Caddy/Nginx + sertifikat HTTPS, lalu set
`VITE_N8N_WEBHOOK_URL` ke domain tersebut.

---

## 8. CORS

Webhook sekarang membatasi origin ke:

```
http://localhost:5173
http://localhost:5174
http://localhost:4173
http://localhost:3000
https://health9.site.je
https://www.health9.site.je
```

Jika nanti domain frontend berubah, edit `allowedOrigins` pada
`n8n/workflows/si-sehat.json`, lalu import + publish + restart (bagian 5).

Cek cepat CORS:

```bash
curl -i -X OPTIONS http://localhost:5678/webhook/predict \
  -H "Origin: http://localhost:5173" \
  -H "Access-Control-Request-Method: POST"
```

Harus muncul `Access-Control-Allow-Origin: http://localhost:5173`.

---

## 9. Troubleshooting

| Gejala | Penyebab | Solusi |
|---|---|---|
| `Failed to fetch` / CORS | Origin tidak ada di `allowedOrigins`, atau workflow belum di-publish | Tambahkan origin, publish + restart |
| 404 `webhook/predict` | Workflow nonaktif | `n8n publish:workflow --id=8xuFCvHVaS6umrrt` lalu restart |
| `Mixed Content` di produksi | Webhook masih `http://` | Pakai URL HTTPS (tunnel/VPS) |
| `Tidak bisa menghubungi webhook` | Container mati / URL salah | `docker compose -f docker-compose.n8n.yml up -d`, cek URL |
| Respons bukan JSON | Request jatuh ke SPA/PHP | Pastikan path `/webhook/predict` dan method POST |
| Perubahan workflow tidak berlaku | n8n belum restart | `docker restart n8n` |

---

## 10. Catatan Keamanan

- Jangan commit `%USERPROFILE%\.n8n` atau `database.sqlite` — berisi credential
  terenkripsi dan hash password. Folder `n8n/backup/*.sqlite` sudah di-ignore.
- Webhook ini **tanpa autentikasi** (sesuai docx). Untuk produksi serius,
  pertimbangkan:
  - Header API key sederhana yang divalidasi di node Code, atau
  - n8n Header Auth pada node Webhook.
- Batasi akses editor n8n (jangan expose `/` ke publik tanpa proteksi).
- `predict.php` lama tidak dipakai lagi; boleh dihapus dari hosting untuk
  mengurangi permukaan serangan.
