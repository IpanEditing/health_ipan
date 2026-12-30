# 📤 LANGKAH UPLOAD — Versi Paling Sederhana

> **Penting:** folder yang dipakai adalah
> `C:\xampp\htdocs\health`
> **Bukan** `C:\xampp\htdocs\sisehat-main`.
> Folder `sisehat-main` adalah versi lama, abaikan saja.

---

## Bagian 1 — Upload Tampilan Web (React)

**Ambil dari:** `C:\xampp\htdocs\health\dist\`

**Upload ke:** `/htdocs/` di InfinityFree

Yang di-upload (isi folder `dist`, bukan foldernya):

- [ ] `index.html`
- [ ] `.htaccess`
- [ ] `favicon.svg`
- [ ] `icons.svg`
- [ ] folder `assets/` beserta **semua** file di dalamnya

**Saran:** hapus dulu folder `assets` lama di hosting, lalu upload folder
`assets` yang baru. Ini mencegah file lama menumpuk.

---

## Bagian 2 — Upload Dapur PHP (Backend)

**Ambil dari:** `C:\xampp\htdocs\health\htdocs\sisehat\api-sisehat\`

**Upload ke:** `/htdocs/sisehat/api-sisehat/`

Yang di-upload:

- [ ] `.htaccess`
- [ ] `config.php`
- [ ] `config.local.example.php`
- [ ] `login.php`
- [ ] `register.php`
- [ ] `get_profile.php`
- [ ] `save_profile.php`
- [ ] `update_profile.php`
- [ ] `update_usaha.php`
- [ ] `save_assessment.php`
- [ ] `history_assessment.php`
- [ ] `compare.php`
- [ ] `get_umkm.php`
- [ ] `save_prediction.php`
- [ ] `get_prediksi_log.php`
- [ ] `get_laporan.php`
- [ ] `get_all_assessments.php`
- [ ] `get_results.php`
- [ ] `predict.php`
- [ ] `import_json_assessment.php`

> **Jangan upload** `config.local.php` dari komputer. File itu dibuat
> langsung di server (lihat Bagian 3).

---

## Bagian 3 — Buat File Password di Server

Di InfinityFree File Manager, masuk ke:

`/htdocs/sisehat/api-sisehat/`

Buat file baru bernama **`config.local.php`**, isinya:

```php
<?php
$host = "sql1211.infinityfree.com";
$user = "if0_43374478";
$pass = "PASSWORD_DATABASE_ANDA";
$db   = "if0_43374478_health_db";
```

> **Host MySQL harus disalin persis dari cPanel → MySQL Databases.**
> Project ini sebelumnya memakai `sql101.infinityfree.com` dan itu **salah**,
> karena akunnya ada di server `sql1211`. Salah host membuat gagal koneksi.

Ganti `PASSWORD_DATABASE_ANDA` dengan password MySQL dari cPanel.

> Kalau password tidak diubah, isinya sama dengan yang ada di komputer Anda.
> File ini tidak boleh dibagikan ke siapa pun.

---

## Bagian 3b — Cek dulu apakah database benar-benar jalan

upload file **`db-check.php`** ke `/htdocs/sisehat/api-sisehat/`, lalu buka di browser:

```
https://health9.site.je/sisehat/api-sisehat/db-check.php
```

Yang harus muncul:

- `config.local.php : ADA`
- `Koneksi MySQL : BERHASIL`
- jumlah baris tabel `users`, `usaha`, `asesmen`

**Kalau yang muncul "config.local.php TIDAK ADA"** → itulah penyebab profil
terus diminta lengkapi dan eksplorasi kosong. Buat file itu dulu (Bagian 3).

**Kalau koneksi GAGAL** → password/host di `config.local.php` salah.
Cek lagi di cPanel → MySQL Databases.

> Setelah selesai, **hapus `db-check.php` dari server**.

---

## Bagian 4 — Database

- Kalau database **sudah ada isinya** (sudah ada user): **jangan import seluruh dump**.
- Kalau benar-benar baru: import `health_db.sql` lewat phpMyAdmin.

**Tambahan untuk `prediksi_log`:**
Import file `htdocs\sisehat\api-sisehat\prediksi_log.sql` lewat phpMyAdmin
(database `if0_43374478_health_db`). File ini aman dijalankan berulang kali
karena memakai `CREATE TABLE IF NOT EXISTS`.

Setelah itu upload `save_prediction.php` dan `get_prediksi_log.php` (Bagian 2).

---

## Bagian 5 — Tes

1. Buka `https://health9.site.je/` → halaman depan harus muncul.
2. Buka `https://health9.site.je/login` → coba login.
3. Buka `https://health9.site.je/prediksi` → isi 6 faktor → klik
   **Prediksi Sekarang**.
4. Kalau muncul kotak hasil berwarna (hijau/kuning/merah), berarti berhasil.

### Tes data tersimpan (ini yang tadi bermasalah)

> **Penting:** data yang Anda isi dulu **tidak pernah benar-benar masuk
> database** — hanya tersimpan di browser, karena alamat API-nya salah.
> Jadi wajar kalau sekali ini disuruh mengisi lagi. Isi **satu kali saja**
> dengan versi baru; setelah itu baru tersimpan permanen di database.

5. Login dengan akun yang sudah pernah dipakai.
6. Isi profil sekali lagi, lalu **logout dan login lagi**.
8. Pastikan **tidak** disuruh "Lengkapi Profil" lagi.
9. Buka **Asesmen**, isi sampai selesai → harus muncul halaman **Hasil**.
10. Buka **Rekomendasi** dan **Perbandingan** → data harus tampil.
11. Buka **Eksplorasi** → nama usaha Anda harus muncul di daftar.
    - Kalau belum ada UMKM lain, akan muncul kuning:
      "Menampilkan data contoh untuk keperluan demo". Itu **normal**.
12. Halaman eksplorasi memperbarui sendiri tiap **15 detik**. Bisa juga
    klik **Muat ulang**.
13. **Logout**, lalu login lagi dengan akun yang sama.
14. Cek lagi **Hasil / Rekomendasi / Perbandingan** → harus tetap ada.
    Sekarang data diambil dari database, bukan hanya dari browser.

> Kalau login menampilkan pesan "Gagal terhubung ke server", jangan panik
> dan jangan mengira berhasil. Itu berarti file PHP di Bagian 2 belum
> ter-upload atau `config.local.php` belum ada.

---

## Bagian 6 — Kalau Tunnel Mati

Tanda-tandanya:

- Halaman prediksi muncul pesan **"Tidak bisa menghubungi webhook n8n"**.
- Alamat tunnel dibuka di browser → muncul error Cloudflare.

Penyebab umum:

- Laptop dimatikan / restart.
- Docker Desktop ditutup.
- Container `n8n-quick-tunnel` berhenti.
- Internet putus lama.

### Cara memperbaiki (paling mudah)

1. Buka folder `C:\xampp\htdocs\health\scripts`
2. Klik dua kali **`start-n8n-tunnel.bat`**
3. Tunggu sampai muncul tulisan seperti:
   `Webhook : https://xxxx.trycloudflare.com/webhook/predict`
4. Tutup jendela setelah selesai.
5. Upload lagi isi folder `dist\` ke `/htdocs/` (Bagian 1).

> Sekarang tes webhook dijalankan **dari dalam container n8n**, bukan dari Windows.
> Jadi kalau DNS Windows masih menyimpan cache lama, tes tetap akurat.
>
> Kalau muncul **"Tunnel not found"** di log tunnel, jalankan:
> `scripts\start-n8n-tunnel.ps1 -NewTunnel -Build`, lalu upload ulang `dist\`.
> Skrip sekarang otomatis menunggu 60 detik dan mencoba 8 kali.

> Kalau tunnel masih hidup, skrip akan **memakai URL yang sama** supaya
> alamat tidak berubah-ubah. Untuk memaksa alamat baru, jalankan lewat
> PowerShell: `scripts\start-n8n-tunnel.ps1 -NewTunnel -Build`

### Cara cepat tanpa upload (hanya untuk komputer sendiri)

1. Buka website, tekan `F12` → tab **Console**
2. Tempel perintah ini (ganti alamatnya):

```js
localStorage.setItem("n8nWebhookUrl", "https://ALAMAT-BARU.trycloudflare.com/webhook/predict");
location.reload();
```

> Cara ini hanya berlaku di browser yang dipakai. Kalau orang lain membuka
> dari HP/laptop mereka, mereka tetap memakai alamat lama. Jadi untuk demo
> di banyak perangkat, tetap build + upload ulang.

---

## Ringkasan Cepat

| Pertanyaan | Jawaban |
|---|---|
| Folder mana yang dipakai? | `C:\xampp\htdocs\health` |
| Upload tampilan dari mana? | `health\dist\` → `/htdocs/` |
| Upload PHP dari mana? | `health\htdocs\sisehat\api-sisehat\` → `/htdocs/sisehat/api-sisehat/` |
| File password di mana? | `/htdocs/sisehat/api-sisehat/config.local.php` |
| Cara nyalakan n8n? | klik `scripts\start-n8n.bat` |
| Cara nyalakan tunnel + build? | klik `scripts\start-n8n-tunnel.bat` |
| Kalau URL tunnel berubah? | jalankan `.bat`, lalu upload ulang `dist\` |
