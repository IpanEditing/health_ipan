@echo off
REM ============================================================
REM Klik dua kali file ini untuk:
REM   1. Menyalakan n8n (kalau belum jalan)
REM   2. Menyalakan tunnel Cloudflare
REM   3. Mendapat URL HTTPS baru
REM   4. Menulis URL ke .env.production
REM   5. Build ulang folder dist\
REM ============================================================

cd /d "%~dp0.."

echo.
echo ============================================
echo  Menyiapkan n8n + tunnel + build frontend
echo ============================================
echo.

powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0start-n8n-tunnel.ps1" -Build

echo.
echo ============================================
echo  Selesai. Salin URL webhook di atas.
echo  Lalu upload isi folder dist\ ke /htdocs/
echo ============================================
pause
