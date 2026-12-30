# Pembersihan Server (wajib sebelum submit)

Dua langkah ini kecil, tapi termasuk penilaian **sikap / keamanan kredensial**
(CPL-1 dan CPMK-7 pada modul).

---

## 1. Hapus `db-check.php`

File itu dibuat hanya untuk diagnosis database. Sekarang sudah tidak diperlukan
dan sebaiknya tidak ditinggalkan di server.

**Caranya:**

1. cPanel → File Manager
2. Masuk ke `/htdocs/sisehat/api-sisehat/`
3. Centang **`db-check.php`**
4. Klik **Delete**
5. Konfirmasi

Setelah dihapus, coba buka:

```
https://health9.site.je/sisehat/api-sisehat/db-check.php
```

Harus muncul **404 / tidak ditemukan**.

---

## 2. Kembalikan `config.local.example.php` ke placeholder

Di server, file example ini pernah ikut terisi password asli saat troubleshooting.
File contoh **tidak boleh** berisi kredensial asli.

**Caranya:**

1. File Manager → `/htdocs/sisehat/api-sisehat/`
2. Klik kanan **`config.local.example.php`** → **Edit**
3. Timpa seluruh isinya dengan ini:

```php
<?php
// ==========================================
// KREDENSIAL DATABASE (LOKAL - JANGAN DI-COMMIT)
// ==========================================
// Salin file ini menjadi config.local.php lalu isi nilai sebenarnya.
// File config.local.php sudah masuk .gitignore.
//
// Contoh untuk InfinityFree:
//   $host = "sqlXXX.infinityfree.com";
//   $user = "if0_XXXXXXXX";
//   $pass = "password-database-anda";
//   $db   = "if0_XXXXXXXX_health_db";

$host = "sqlXXX.infinityfree.com";
$user = "if0_XXXXXXXX";
$pass = "GANTI_DENGAN_PASSWORD_DATABASE";
$db   = "if0_XXXXXXXX_health_db";
```

4. Simpan

Atau lebih mudah: upload ulang file dari komputer:

```
C:\xampp\htdocs\health\htdocs\sisehat\api-sisehat\config.local.example.php
```

**Jangan** mengubah `config.local.php` — file itulah yang berisi kredensial asli
dan memang harus tetap ada di server.

---

## Bukti yang bisa dikumpulkan

- Screenshot File Manager setelah `db-check.php` dihapus
- Screenshot isi `config.local.example.php` yang sudah placeholder

---

## Checklist ringkas

- [ ] `db-check.php` dihapus dari server
- [ ] `config.local.example.php` berisi placeholder
- [ ] `config.local.php` tidak ikut di-commit ke Git
- [ ] `LAPORAN_MEASURE.md` sudah diisi skor SUS
      ⚠️ saat ini masih data simulasi — ganti dengan 5 responden asli
