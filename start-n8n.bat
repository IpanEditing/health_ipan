@echo off
REM Menyalakan n8n saja (tanpa tunnel, tanpa build).
cd /d "%~dp0.."
docker compose -f docker-compose.n8n.yml up -d
echo.
echo n8n berjalan. Buka editor: http://localhost:5678
pause
