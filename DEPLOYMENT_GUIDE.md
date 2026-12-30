# 🚀 PANDUAN DEPLOYMENT KE INFINITYFREE

## CHECKLIST PRE-DEPLOYMENT

### 1. Files yang Sudah Siap
- ✅ `dist/` - Build production React (sudah jadi)
- ✅ `htdocs/sisehat/api-sisehat/` - Backend PHP yang sudah di-hardening (sumber)
- ✅ `public/.htaccess` - Routing config untuk React

### 2. Struktur File di InfinityFree
```
/htdocs/                              (Root domain: health9.site.je)
├── index.html                        (dari dist/)
├── assets/                           (dari dist/assets/)
│   ├── index-*.js
│   ├── index-*.css
│   └── ...
├── .htaccess                         (dari public/.htaccess)
├── favicon.svg                       (dari dist/)
├── icons.svg                         (dari dist/)
└── sisehat/
    └── api-sisehat/                  (WAJIB: sesuai API_BASE_URL di src/service/api.js)
        ├── config.php
        ├── config.local.php          (dibuat di server, tidak di-commit)
        ├── config.local.example.php
        ├── .htaccess
        ├── login.php
        ├── register.php
        ├── get_profile.php
        ├── save_profile.php
        ├── save_assessment.php
        ├── history_assessment.php
        ├── compare.php
        ├── get_umkm.php
        ├── get_all_assessments.php
        ├── get_results.php
        ├── update_profile.php
        ├── update_usaha.php
        ├── predict.php
        └── import_json_assessment.php
```

> `src/service/api.js` memakai:
> `API_BASE_URL = "https://health9.site.je/sisehat/api-sisehat"`.
> Jadi folder API **harus** berada di `/htdocs/sisehat/api-sisehat/`.
> Aturan kompatibilitas di `.htaccess` hanya cadangan jika Anda memilih
> menaruhnya di `/htdocs/api-sisehat/`.

---

## 🔐 LANGKAH 1: LOGIN KE INFINITYFREE

1. Buka: https://infinityfree.com/
2. Login dengan akun Anda
3. Pilih website: **health9.site.je**
4. Klik **"Control Panel"** atau **"File Manager"**

---

## 📁 LANGKAH 2: BACKUP DATA LAMA (OPSIONAL)

Jika ada file lama di `/htdocs/`:
1. Masuk File Manager
2. Pilih folder `/htdocs/`
3. Klik **Compress** untuk backup
4. Download backup.zip
5. Hapus semua file lama (KECUALI folder `sisehat` jika sudah ada)

---

## 📤 LANGKAH 3: BUILD & UPLOAD FRONTEND (React Build)

### A. Build dengan URL webhook yang benar

Sebelum build, pastikan `.env.production` berisi URL webhook n8n yang sedang aktif:

```bash
# .env.production
VITE_N8N_WEBHOOK_URL=https://xxxx.trycloudflare.com/webhook/predict
```

Jika memakai Cloudflare Quick Tunnel, cukup jalankan:

```powershell
powershell -ExecutionPolicy Bypass -File scripts\start-n8n-tunnel.ps1 -Build
```

Build manual:

```bash
npm run build
```

### B. Upload via File Manager (Recommended)
1. Buka **File Manager** dari cPanel InfinityFree
2. Masuk ke folder `/htdocs/`
3. Klik **Upload**
4. Upload file-file ini dari folder `dist/`:
   - `index.html`
   - `favicon.svg`
   - `icons.svg`
   - `.htaccess` (dari `public/.htaccess` di project Anda)

5. Buat folder baru bernama `assets` di `/htdocs/`
6. Masuk ke folder `/htdocs/assets/`
7. Upload **SEMUA** file dari `dist/assets/`
   (nama file berubah setiap build, jadi upload semuanya dan hapus file lama)

### C. Via FTP (Alternatif - Lebih Cepat)
```
Host: ftpupload.net atau ftp.health9.site.je
Username: (dari control panel)
Password: (dari control panel)
Port: 21

Upload folder dist/ isi ke /htdocs/
```

---

## 📤 LANGKAH 4: UPLOAD BACKEND (PHP API)

Target folder: **`/htdocs/sisehat/api-sisehat/`**, karena `API_BASE_URL` di
`src/service/api.js` mengarah ke `https://health9.site.je/sisehat/api-sisehat`.

### Jika Folder `sisehat/api-sisehat/` SUDAH ADA di Hosting:
1. Masuk ke `/htdocs/sisehat/api-sisehat/`
2. **BACKUP** file `config.local.php` yang lama (simpan password database)
3. **DELETE** semua file PHP lama
4. Upload file PHP baru dari `htdocs/sisehat/api-sisehat/`:
   - `config.php` (tanpa password; kredensial dari `config.local.php`)
   - `config.local.example.php`
   - `.htaccess`
   - `login.php`
   - `register.php`
   - `get_profile.php`
   - `save_profile.php`
   - `save_assessment.php`
   - `history_assessment.php`
   - `compare.php`
   - `get_umkm.php`
   - `get_all_assessments.php`
   - `get_results.php`
   - `update_profile.php`
   - `update_usaha.php`
   - `predict.php`
   - `import_json_assessment.php`

### Jika Folder BELUM ADA:
1. Masuk ke `/htdocs/`
2. Buat folder `sisehat`
3. Masuk ke `/htdocs/sisehat/`
4. Buat folder `api-sisehat`
5. Masuk ke `/htdocs/sisehat/api-sisehat/`
6. Upload semua file PHP

---

## ⚙️ LANGKAH 5: BUAT config.local.php

`config.php` **tidak lagi menyimpan password**. Kredensial dibaca dari
`config.local.php` (tidak di-commit) atau environment variable.

1. Upload `config.local.example.php` sebagai referensi.
2. Di server, buat file `config.local.php` di folder yang sama:

```php
<?php
$host = "sqlXXX.infinityfree.com";     // MySQL Hostname dari cPanel
$user = "if0_XXXXXXXX";                 // Username MySQL dari cPanel
$pass = "PASSWORD_DATABASE_ANDA";       // Password MySQL dari cPanel
$db   = "if0_XXXXXXXX_health_db";       // Nama database dari cPanel
```

> Jangan pernah commit atau membagikan isi `config.local.php`.
> File ini sudah masuk `.gitignore` dan diblokir dari akses web oleh `.htaccess`.

**Cara Cek Kredensial Database:**
1. Buka cPanel InfinityFree
2. Pilih **MySQL Databases**
3. Lihat informasi:
   - MySQL Hostname
   - Database Name
   - Username
   - Password (jika lupa, reset password)

---

## 🗄️ LANGKAH 6: IMPORT DATABASE (JIKA BELUM)

1. Buka **phpMyAdmin** dari cPanel
2. Pilih database: `if0_43374478_health_db`
3. Klik tab **Import**
4. Choose file: `health_db.sql` dari project Anda
5. Klik **Go**
6. Tunggu sampai selesai

**Jika Sudah Ada Data:**
- JANGAN import ulang jika database sudah ada data user
- Hanya import jika fresh install

---

## 🔒 LANGKAH 7: PROTEKSI FILE KONFIGURASI

File `.htaccess` sudah disiapkan di `htdocs/sisehat/api-sisehat/.htaccess`.
Upload file itu ke **`/htdocs/sisehat/api-sisehat/.htaccess`**.

Isinya memblokir akses web langsung ke:

- `config.php`
- `config.local.php`
- `config.local.example.php`
- file `*.sql` dan `*.log`

sekaligus mematikan `display_errors` agar pesan error PHP tidak bocor ke publik.

---

## ✅ LANGKAH 8: TESTING

### 1. Test Frontend
- Buka: https://health9.site.je/
- Cek apakah landing page muncul
- Cek routing: https://health9.site.je/login

### 2. Test Backend API
- Buka browser console (F12)
- Login dengan akun test
- Perhatikan Network tab, pastikan:
  - Status: 200 OK
  - Response: JSON valid
  - CORS: Tidak ada error

### 3. Test Full Flow
1. Register akun baru
2. Login
3. Isi profil usaha
4. Isi asesmen
5. Lihat hasil
6. Lihat perbandingan
7. Cek eksplorasi data

---

## 🐛 TROUBLESHOOTING

### Error: "500 Internal Server Error"
**Penyebab:**
- Syntax error di PHP (tapi sudah kita validasi)
- Permission file salah
- Database connection error

**Solusi:**
1. Cek error log di cPanel > Error Logs
2. Pastikan permission file PHP: 644
3. Cek config.php kredensial database

### Error: "CORS Policy Blocked"
**Penyebab:**
- CORS header tidak sesuai
- Request dari domain lain

**Solusi:**
- Pastikan header di config.php: `Access-Control-Allow-Origin: https://health9.site.je`
- Jangan ada space atau typo di domain

### Error: "404 Not Found" untuk Routes
**Penyebab:**
- `.htaccess` tidak ada atau salah
- mod_rewrite tidak enable

**Solusi:**
- Pastikan file `.htaccess` ada di `/htdocs/`
- Isi sesuai `public/.htaccess` di project

### Database Connection Failed
**Penyebab:**
- Kredensial salah
- Database belum dibuat
- Server MySQL down

**Solusi:**
1. Cek kredensial di cPanel > MySQL Databases
2. Pastikan database exist
3. Test connection via phpMyAdmin

---

## 📊 MONITORING POST-DEPLOY

### 1. Error Logs
- Buka cPanel > Error Logs
- Monitor error PHP
- Fix jika ada issue

### 2. Access Logs
- Buka cPanel > Access Logs
- Monitor traffic
- Cek endpoint yang sering diakses

### 3. Database Performance
- Buka phpMyAdmin
- Monitor jumlah data
- Pastikan query tidak lambat

---

## 🎯 CHECKLIST FINAL

- [ ] File frontend (dist/) uploaded ke /htdocs/
- [ ] File backend (PHP) uploaded ke /htdocs/sisehat/api-sisehat/
- [ ] config.local.php dibuat di server (berisi kredensial)
- [ ] .htaccess proteksi konfigurasi diupload ke /htdocs/sisehat/api-sisehat/
- [ ] Database imported (jika fresh install)
- [ ] .htaccess untuk React routing ada
- [ ] `.env.production` berisi URL webhook n8n yang aktif
- [ ] Test landing page loading
- [ ] Test login/register
- [ ] Test profile save
- [ ] Test assessment save
- [ ] Test API endpoints response
- [ ] Test halaman /prediksi (webhook n8n)
- [ ] Check browser console no errors
- [ ] Check error logs di cPanel

---

## 🔐 POST-DEPLOYMENT SECURITY

### SEGERA Setelah Deploy:
1. **Test semua endpoint** pastikan working
2. **Rotate password database** karena password lama pernah tertulis di dokumen
3. **Pastikan `config.local.php` tidak pernah di-commit** (sudah masuk `.gitignore`)
4. **Jangan bagikan URL editor n8n** hasil tunnel ke publik

---

## 📞 SUPPORT

Jika ada masalah:
1. Cek error logs di cPanel
2. Cek browser console (F12)
3. Test API endpoint langsung via Postman
4. Screenshot error message untuk debugging

---

**SELAMAT! Aplikasi Anda siap production! 🚀**
