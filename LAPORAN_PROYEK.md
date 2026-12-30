# Laporan Proyek Kelompok — Dashboard Kesehatan UMKM

Mata kuliah: Otomasi Alur Data dan Dashboard Berpusat Pengguna  
Studi kasus: Dashboard Kesehatan UMKM — 428 responden, 6 faktor kesehatan organisasi  
Format mengikuti **Bagian 7.2 modul** (laporan tertulis komprehensif).

> Petunjuk: teks dalam tanda `[...]` adalah placeholder. Ganti dengan data/
> gambar sesuai keterangan di `DAFTAR_BUKTI.md`.

---

## Ringkasan Eksekutif

Proyek ini membangun dashboard kesehatan UMKM yang menggantikan pengolahan data
survei manual di Excel. Data 428 responden dengan enam faktor kini diolah otomatis
melalui workflow n8n, disimpan di database, dan ditampilkan kembali dalam bentuk
grafik, perbandingan, rekomendasi, eksplorasi, serta prediksi real-time.

Hasil utama:

- Waktu pengolahan berkurang dari **2–3 hari** menjadi hitungan detik
- Response time webhook rata-rata **93,5–125 ms** (target < 500 ms)
- Seluruh prediksi tercatat di tabel `prediksi_log` (audit trail)
- Notifikasi otomatis dikirim ke Telegram untuk prediksi dan monitoring

---

## I. Pendahuluan (Plan)

### 1.1 Latar belakang

UMKM binaan sebelumnya tidak memiliki alat untuk mengukur kesehatan organisasi
secara objektif. Data survei hanya tersimpan di Excel dan diolah manual:
analis menghitung rata-rata, median, dan simpangan baku satu per satu, lalu
membuat grafik dan menyusun laporan. Proses ini memakan waktu 2–3 hari dan
rawan salah hitung.

### 1.2 Tujuan

Membangun pipeline data otomatis berbasis UCD yang mampu:

1. Menerima input UMKM baru secara real-time
2. Menghitung prediksi kesehatan organisasi
3. Menyimpan seluruh hasil ke database
4. Menampilkan ringkasan dan perbandingan melalui dashboard
5. Mengirim notifikasi bersyarat ke Telegram

### 1.3 Ruang lingkup

| Termasuk | Tidak termasuk |
|---|---|
| 6 faktor kesehatan organisasi | Penilaian keuangan mendalam |
| 428 responden dataset awal | Integrasi sistem akuntansi eksternal |
| Webhook + Schedule | Named Cloudflare Tunnel berbayar |
| MySQL InfinityFree + n8n Docker | Deploy VPS produksi |

### 1.4 Target terukur

| Metrik | Target | Bukti |
|---|---|---|
| Response time | < 500 ms | `LAPORAN_MEASURE.md` |
| Skor SUS | ≥ 80 | ⚠️ masih data simulasi |
| Uji batas status | 100% benar | `DOKUMEN_TUGAS_T1_T2.md` |
| Log prediksi | 100% tercatat | `get_prediksi_log.php` |

---

## II. Analisis Pengguna (Research)

### 2.1 Persona

| Persona | Kebutuhan utama |
|---|---|
| Data Analis | Mengolah 428 responden tanpa Excel manual |
| Pengelola UMKM | Melihat hasil prediksi usahanya dengan cepat |
| Pendamping UMKM | Memantau UMKM yang perlu intervensi |

### 2.2 User journey manual

```
Kuesioner → input Excel → hitung manual → grafik manual → laporan (2–3 hari)
```

### 2.3 Pain point

1. Proses manual memakan waktu berhari-hari
2. Risiko kesalahan perhitungan tinggi
3. Tidak ada visualisasi interaktif
4. Sulit membandingkan antar UMKM
5. Tidak ada fitur prediksi

### 2.4 Matriks keterlacakan

Lihat `DOKUMEN_TUGAS_T1_T2.md` bagian T-1 (K1–K5).

---

## III. Rancangan (Design)

### 3.1 Arsitektur sistem

```
Browser (React)
   ├── PHP API (auth, profil, asesmen, UMKM)
   │        └── MySQL InfinityFree
   └── Webhook n8n (/predict, /predict-uas)
            ├── Code (validasi + prediksi)
            ├── Respond to Webhook → browser
            ├── prediksi_log → MySQL
            └── Telegram

Schedule n8n (si-sehat UAS Time)
   ├── tiap 10 menit → monitoring → Telegram
   └── 07:00 → laporan SQL → Telegram
```

### 3.2 Pemilihan trigger

| Kebutuhan | Trigger | Alasan |
|---|---|---|
| Formulir real-time | Webhook | Pengguna menunggu balasan |
| Monitoring rutin | Schedule | Tidak ada yang menunggu |
| Laporan harian | Schedule cron | Waktu tetap |
| Debugging | Manual | Uji sebelum publish |

Lihat `DOKUMEN_TUGAS_T1_T2.md` bagian T-2.

### 3.3 Skema basis data

Tabel utama:

| Tabel | Isi | Jumlah baris (dokumentasi) |
|---|---|---|
| `users` | Akun pengguna | 431 |
| `usaha` | Profil UMKM | 430 |
| `asesmen` | Hasil asesmen | 3.087 |
| `prediksi_log` | Riwayat prediksi | 24 |

![Gambar 1. Struktur tabel pada database if0_43374478_health_db](laporan/gambar/01-struktur-tabel.png)

**Gambar 1.** Struktur tabel pada database `if0_43374478_health_db`.

### 3.4 Rancangan workflow

- `si-sehat` — webhook produksi
- `si-sehat UAS` — webhook tugas + log
- `si-sehat UAS Time` — jadwal + laporan SQL

![Gambar 2. Canvas workflow si-sehat UAS](laporan/gambar/02-canvas-si-sehat-uas.png)

**Gambar 2.** Workflow `si-sehat UAS`: Webhook → Code → If-Else → Respond/Telegram → `prediksi_log`.

![Gambar 3. Canvas workflow si-sehat UAS Time](laporan/gambar/03-canvas-si-sehat-uas-time.png)

**Gambar 3.** Workflow `si-sehat UAS Time`: jadwal 10 menit + laporan SQL 07:00.

![Gambar 4. Canvas workflow si-sehat produksi](laporan/gambar/04-canvas-si-sehat.png)

**Gambar 4.** Workflow `si-sehat` untuk website produksi.

![Gambar 5. Hasil prediksi di halaman /prediksi](laporan/gambar/05-hasil-prediksi-web.png)

**Gambar 5.** Hasil prediksi 23/30 (SEHAT) ditampilkan di halaman `/prediksi`.

![Gambar 6. Notifikasi Telegram](laporan/gambar/06-pesan-telegram.png)

**Gambar 6.** Prediksi dan monitoring terkirim ke Bot Tugas DIP.

### 3.5 Keamanan

- Password disimpan hashed (`password_hash`)
- Kredensial MySQL tidak disimpan di repository
- `.htaccess` memblokir akses langsung ke file konfigurasi
- File diagnosis `db-check.php` sudah dihapus dari server

> Kolom `password` sengaja **tidak** ditampilkan di laporan.

---

## IV. Implementasi

### 4.1 Lingkungan

- Docker + Docker Compose (`docker-compose.n8n.yml`)
- n8n container port 5678, volume `.n8n`
- Cloudflare Quick Tunnel untuk ekspos webhook
- MySQL InfinityFree `sql211.infinityfree.com`

### 4.2 Workflow dan endpoint

| Komponen | File |
|---|---|
| Workflow utama | `n8n/workflows/si-sehat.json` |
| Workflow UAS | `n8n/workflows/si-sehat-uas.json` |
| Workflow jadwal | `n8n/workflows/si-sehat-uas-time.json` |
| Endpoint prediksi | `save_prediction.php` |
| Endpoint laporan | `get_prediksi_log.php`, `get_laporan.php` |

### 4.3 Query SQL

File `sql/jobsheet6.sql` berisi 6 query: SELECT, CASE, INNER JOIN,
LEFT JOIN, GROUP BY + agregat + HAVING.

![Gambar 7. Hasil query T5 GROUP BY per kategori](laporan/gambar/07-query-t5.png)

**Gambar 7.** Query T5 — ringkasan skor per kategori dengan `GROUP BY`, `AVG`, `MIN`, `MAX`, dan `HAVING`.

> Pesan kuning *"Current selection does not contain a unique column"* di
> phpMyAdmin adalah hal normal untuk query agregat: hasilnya tidak memiliki
> primary key, jadi fitur edit/checkbox tidak tersedia. Ini **bukan error**.

Hasil yang benar:

| kategori | jumlah_asesmen | rata_skor | skor_min | skor_max |
|---|---|---|---|---|
| Kuliner | 3087 | 54,27 | 32,78 | 82,39 |

![Gambar 8. Tabel prediksi_log](laporan/gambar/08-prediksi-log.png)

**Gambar 8.** Riwayat prediksi tersimpan di tabel `prediksi_log`.

### 4.4 Kendala dan solusi

| Kendala | Solusi |
|---|---|
| Alamat API salah (`/api-sisehat/`) | Helper API terpusat |
| Login memakai user palsu | Fallback dihapus, data ditarik dari DB |
| Host MySQL salah (`sql101`) | Diganti `sql1211` sesuai cPanel |
| Anti-bot InfinityFree | Cookie `__test` dihitung di Code node n8n |
| Webhook dan jadwal bercampur | Dipisah ke dua workflow |

---

## V. Evaluasi (Adapt–Measure)

### 5.1 Uji fungsi

- Uji batas skor 12/13/18/19/24/25 → semua status benar
- Input tidak valid → HTTP 400
- Logout/login → data tetap tersimpan

### 5.2 Response time

Rata-rata **93,5–125 ms**, target < 500 ms → **tercapai**.

### 5.3 Skor SUS

Saat ini masih **data simulasi (81,5)**. Sebelum submit, ganti dengan
5 responden asli. Lihat `LAPORAN_MEASURE.md`.

### 5.4 Iterasi perbaikan

| Siklus | Perbaikan |
|---|---|
| 1 | Perbaikan alamat API dan sinkronisasi profil |
| 2 | Pemisahan workflow webhook dan jadwal |
| 3 | Penambahan `prediksi_log` dan laporan SQL |

---

## VI. Kesimpulan dan Saran

Proyek berhasil membangun pipeline data otomatis dari input UMKM hingga
prediksi, penyimpanan, notifikasi, dan laporan. Seluruh komponen utama sudah
berjalan di lingkungan Docker dan hosting produksi.

Saran pengembangan lanjutan:

1. Mengganti Quick Tunnel dengan named tunnel/VPS agar URL permanen
2. Menambahkan autentikasi API key pada webhook
3. Mengintegrasikan prediksi langsung ke halaman hasil asesmen
4. Melengkapi data SUS responden asli

---

## Lampiran

- `DOKUMEN_TUGAS_T1_T2.md`
- `LAPORAN_MEASURE.md`
- `sql/jobsheet6.sql`
- `N8N_WEBHOOK_GUIDE.md`
- `BERSIHKAN_SERVER.md`
- Export workflow n8n (JSON)
- Screenshot antarmuka dan database — lihat `DAFTAR_BUKTI.md`
