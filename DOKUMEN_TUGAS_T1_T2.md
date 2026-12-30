# Tugas T-1 dan T-2 — Dashboard Kesehatan UMKM

Dokumen ini melengkapi artefak tertulis untuk **Bagian 7.1 (Tugas Individu Terstruktur)**
modul Otomasi Alur Data dan Dashboard Berpusat Pengguna.

- **T-1** → pertemuan 1–2, bobot 2%, CPMK-1
- **T-2** → pertemuan 6, bobot 3%, CPMK-2

---

# T-1 — Context of Use, Pain Point, dan Matriks Keterlacakan

## 1. Context of use

### Pengguna 1 — Data Analis

| Aspek | Isi |
|---|---|
| Siapa | Mahasiswa/analis yang mengolah data survei 428 responden |
| Tugas utama | Menyiapkan data, menghitung rata-rata, membuat grafik, menyusun laporan |
| Perangkat | Laptop, browser, Excel, dashboard web |
| Lingkungan | Laboratorium komputer / kerja kelompok |

### Pengguna 2 — Pengelola UMKM

| Aspek | Isi |
|---|---|
| Siapa | Pemilik usaha yang ingin tahu kesehatan organisasinya |
| Tugas utama | Mengisi formulir, melihat hasil prediksi, membaca rekomendasi |
| Perangkat | Handphone atau laptop, browser |
| Lingkungan | Di lokasi usaha, dengan koneksi internet |

### Pengguna 3 — Pendamping UMKM

| Aspek | Isi |
|---|---|
| Siapa | Pendamping yang memberi arahan perbaikan UMKM binaan |
| Tugas utama | Memantau UMKM yang perlu intervensi, membandingkan antar UMKM |
| Perangkat | Laptop, browser, notifikasi Telegram |
| Lingkungan | Kantor / saat pendampingan lapangan |

## 2. User journey manual (sebelum ada sistem)

```
Petugas survei mengumpulkan kuesioner
   ↓
Analis menginput ke Excel
   ↓
Menghitung rata-rata, median, simpangan baku manual
   ↓
Membuat grafik secara manual
   ↓
Menyusun laporan (2–3 hari)
```

## 3. Pain point (masalah yang ditemukan)

1. **Proses lama** — mengolah 428 responden butuh 2–3 hari.
2. **Rawan salah hitung** — perhitungan manual di Excel mudah keliru.
3. **Tidak ada visualisasi interaktif** — grafik dibuat statis satu per satu.
4. **Sulit membandingkan UMKM** — data tersebar dan belum terstruktur.
5. **Tidak ada prediksi otomatis** — analis harus menilai status satu per satu.

## 4. Pemetaan tahap UCD ke komponen pipeline

| Tahap UCD | Komponen pipeline | Keputusan pada proyek |
|---|---|---|
| PLAN | Sumber data & tujuan | 428 responden, 6 faktor, target prediksi otomatis |
| RESEARCH | Ingestion | Formulir butuh respons cepat → Webhook; laporan rutin → Schedule |
| DESIGN | Proses & penyimpanan | n8n menghitung, `prediksi_log` menyimpan hasil |
| ADAPT | Proses & penyajian | Perbaikan alamat API, sinkronisasi DB, eksplorasi real-time |
| MEASURE | Pemantauan | Execution Log, response time, SUS |

## 5. Matriks keterlacakan (minimal 5 pasangan)

| ID | Kebutuhan pengguna | Keputusan rancangan | Komponen pipeline | Metrik uji | Bukti |
|---|---|---|---|---|---|
| K1 | Hasil prediksi muncul segera | Webhook + Respond to Webhook | Ingestion + proses | < 500 ms | ✅ 93,5–125 ms |
| K2 | Ringkasan tanpa Excel manual | Query agregat + Schedule | Simpan + tampil | < 1 detik | ✅ `get_laporan.php` |
| K3 | Formulir mudah dipahami | Slider 1–5 | Penyajian | SUS ≥ 80 | ⚠️ data SUS simulasi 81,5 |
| K4 | Pendamping butuh rekomendasi | Field rekomendasi per status | Proses | Uji batas 12/13/18/19/24/25 | ✅ semua benar |
| K5 | Hasil dapat ditelusuri | `prediksi_log` + Execution Log | Simpan + monitor | 100% eksekusi tercatat | ✅ `get_prediksi_log.php` |

---

# T-2 — Matriks Pemilihan Trigger dan Justifikasi

## 1. Aturan pemilihan

| Pertanyaan | Cenderung Webhook | Cenderung Schedule |
|---|---|---|
| Apa yang memulai proses? | Aksi pengguna / sistem lain | Waktu berlalu |
| Seberapa cepat hasil dibutuhkan? | Detik | Menit sampai hari |
| Pengirim menunggu balasan? | Ya | Tidak |
| Frekuensi | Tidak teratur | Teratur |
| Eksekusi sia-sia | Tidak ada | Ada saat data tak berubah |

**Manual trigger** dipakai hanya untuk pengembangan dan debugging, bukan layanan.

## 2. Pemilihan untuk 4 skenario

| Skenario | Trigger | Justifikasi |
|---|---|---|
| Formulir prediksi UMKM baru | **Webhook** | Pengguna menunggu hasil langsung; perlu balasan JSON seketika |
| Monitoring kesehatan tiap 10 menit | **Schedule** | Tidak ada yang menunggu; pekerjaan rutin dan teratur |
| Laporan ringkasan jam 07:00 | **Schedule (cron `0 7 * * *`)** | Dijalankan sekali sehari pada jam tertentu |
| Uji node sebelum dipublikasikan | **Manual** | Dijalankan dengan tombol Execute saat debugging |

## 3. Implementasi pada proyek

| Workflow | Trigger | Alasan |
|---|---|---|
| `si-sehat` | Webhook `/predict` | Website produksi butuh jawaban real-time |
| `si-sehat UAS` | Webhook `/predict-uas` | Tugas UAS, hasil langsung + log |
| `si-sehat UAS Time` | Schedule 10 menit + 07:00 | Monitoring dan laporan berkala |

## 4. Hasil uji webhook (bukti)

| Total skor | Status yang diharapkan | Hasil |
|---|---|---|
| 12 | KURANG_SEHAT | ✅ benar |
| 13 | CUKUP_SEHAT | ✅ benar |
| 18 | CUKUP_SEHAT | ✅ benar |
| 19 | SEHAT | ✅ benar |
| 24 | SEHAT | ✅ benar |
| 25 | SANGAT_SEHAT | ✅ benar |
| Input tidak valid (skor 6) | HTTP 400 | ✅ benar |

## 5. Hubungan Schedule dengan IF/Filter

Schedule `si-sehat UAS Time` memakai dua percabangan bersyarat:

- Cabang monitoring → IF `perlu_perhatian > 0` → Telegram
- Cabang laporan → hanya jalan pukul 07:00 WIB → IF pesan tidak kosong → Telegram

Ini mencegah notifikasi dikirim terus-menerus tanpa perubahan data.

---

## Catatan

- T-1 dan T-2 adalah tugas **individu/terstruktur**; bobotnya kecil tapi wajib.
- Bagian yang masih perlu Anda lakukan sendiri: mengganti data SUS simulasi dengan
  5 responden asli, dan mengambil screenshot hasil query di phpMyAdmin untuk JS-6.
