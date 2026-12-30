# Pasang dua workflow UAS sekaligus:
#   1. si-sehat UAS      → Webhook /predict-uas
#   2. si-sehat UAS Time → Jadwal 10 menit + 07:00
#
# Cara pakai:
#   powershell -ExecutionPolicy Bypass -File n8n\apply-uas-split.ps1

$ErrorActionPreference = 'Stop'

$root = Split-Path -Parent $PSScriptRoot
$container = 'n8n'
$dbPath = '/home/node/.n8n/database.sqlite'
$localDb = Join-Path $env:TEMP 'opencode\n8n-split\database.sqlite'
$patcher = Join-Path $root 'n8n\patch-workflow-db.py'
$files = @(
    (Join-Path $root 'n8n\workflows\si-sehat-uas.json'),
    (Join-Path $root 'n8n\workflows\si-sehat-uas-time.json')
)

foreach ($f in $files) {
    if (-not (Test-Path $f)) { throw "File tidak ada: $f" }
}

New-Item -ItemType Directory -Force -Path (Split-Path $localDb) | Out-Null

Write-Host '1. Menghentikan n8n...'
docker stop $container | Out-Null
Start-Sleep -Seconds 3

Write-Host '2. Menyalin database...'
docker cp "${container}:${dbPath}" $localDb | Out-Null

Write-Host '3. Menulis dua workflow...'
foreach ($f in $files) {
    python $patcher $localDb $f
}

Write-Host '4. Mengembalikan database...'
docker cp $localDb "${container}:${dbPath}"

Write-Host '5. Menyalakan n8n...'
docker start $container | Out-Null
Start-Sleep -Seconds 12

docker exec -u root $container sh -c "chown node:node $dbPath; chmod 664 $dbPath; rm -f ${dbPath}-wal ${dbPath}-shm"

Write-Host '6. Restart agar trigger terdaftar...'
docker restart $container | Out-Null
Start-Sleep -Seconds 25

Write-Host "n8n: $(docker inspect -f '{{.State.Status}}' $container)"
Write-Host ''
Write-Host 'Selesai.'
Write-Host '  Webhook : POST http://localhost:5678/webhook/predict-uas'
Write-Host '  Jadwal  : workflow "si-sehat UAS Time" (10 menit + 07:00)'
