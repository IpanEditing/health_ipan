@echo off
title MULAI - n8n + Tunnel + Build
cd /d "%~dp0"

echo.
echo  File ini akan menjalankan semua yang dibutuhkan.
echo  Jangan tutup jendela ini sampai muncul tulisan SELESAI.
echo.

powershell -NoProfile -ExecutionPolicy Bypass -File "scripts\start-n8n-tunnel.ps1" -Build

echo.
echo ============================================
echo  Tekan tombol apa saja untuk menutup.
echo ============================================
pause >nul
