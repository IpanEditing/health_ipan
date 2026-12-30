# Daftar Bukti / Screenshot Laporan

Dokumen ini memberi tahu screenshot mana yang sudah Anda kirim dan mana yang
masih dibutuhkan untuk melengkapi `LAPORAN_PROYEK.md`.

---

## Sudah Anda kirim ✅

| No | Screenshot | Dipakai di Bab |
|---|---|---|
| 1 | phpMyAdmin → Structure (4 tabel: `asesmen`, `prediksi_log`, `usaha`, `users`) | III.3 |
| 2 | phpMyAdmin → Browse tabel `asesmen` (3.087 baris) | III.3, IV |
| 3 | phpMyAdmin → Browse tabel `prediksi_log` (24 baris) | IV, V |
| 4 | phpMyAdmin → Browse tabel `usaha` (430 baris) | III.3, IV |
| 5 | phpMyAdmin → Browse tabel `users` (431 baris) | III.3 |

> Untuk screenshot `users`, sebaiknya **crop/hilangkan kolom `password`** sebelum
> dimasukkan ke laporan.

---

## Sudah dikirim pada batch kedua ✅

| No | Screenshot | Dipakai di Bab |
|---|---|---|
| 6 | Canvas workflow `si-sehat UAS` | III.4 |
| 7 | Canvas workflow `si-sehat UAS Time` | III.4, IV.2 |
| 8 | Canvas workflow `si-sehat` (produksi) | III.4 |
| 9 | Halaman `/prediksi` hasil 23/30 SEHAT | IV, V |
| 10 | Pesan Telegram dari Bot Tugas DIP | IV, V |

Detail nama file ada di `laporan/gambar/README.md`.

---

## Masih dibutuhkan ⚠️

| No | Screenshot / bukti | Dipakai di Bab | Cara mendapatkannya |
|---|---|---|---|
| ~~1~~ | ~~Hasil query T5 di phpMyAdmin~~ | IV.3 | ✅ sudah dikirim — `Kuliner \| 3087 \| 54.27 \| 32.78 \| 82.39` |
| 2 | Execution Log berstatus success | V.1 | Tab **Executions** di n8n, pilih satu eksekusi sukses |
| 3 | Output `ukur_response_time.ps1` | V.2 | Jalankan skrip, screenshot terminal |
| 4 | File Manager (file PHP sudah ter-upload) | IV.1 | Screenshot folder `/htdocs/sisehat/api-sisehat/` |
| 5 | `get_prediksi_log.php` di browser | IV, V | Screenshot JSON berisi `log_id` |
| 6 | Docker container sehat | IV.1 | `docker ps` menunjukkan `n8n` healthy |

Prioritas: **nomor 1** — karena Bab IV butuh bukti query `GROUP BY`/`HAVING`.

---

## Cara memasukkan gambar ke laporan

1. Simpan screenshot ke folder `laporan/gambar/`
2. Ganti placeholder `[Gambar: ...]` di `LAPORAN_PROYEK.md` dengan:

```markdown
![Struktur tabel](gambar/01-struktur-tabel.png)
```

3. Beri nomor dan caption, misalnya:

```markdown
**Gambar 1.** Struktur tabel pada database `if0_43374478_health_db`.
```

---

## Prioritas kalau waktu terbatas

Kalau hanya bisa melampirkan 5 gambar, pilih:

1. Canvas workflow `si-sehat UAS`
2. Canvas workflow `si-sehat UAS Time`
3. Hasil prediksi di halaman `/prediksi`
4. Pesan Telegram
5. Hasil query T5 di phpMyAdmin

Screenshot struktur database yang sudah dikirim tetap dipakai di Bab III.
