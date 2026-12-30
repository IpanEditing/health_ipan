# ============================================================
# Pasang workflow si-sehat ke n8n Docker (versi aktif).
#
# Cara pakai:
#   powershell -ExecutionPolicy Bypass -File n8n\apply-workflow.ps1
#
# Catatan: n8n akan berhenti sebentar saat proses ini berjalan.
# ============================================================

$ErrorActionPreference = 'Stop'

$root = Split-Path -Parent $PSScriptRoot
$container = 'n8n'
$dbPath = '/home/node/.n8n/database.sqlite'
$localDb = Join-Path $env:TEMP 'opencode\n8n-apply\database.sqlite'
$workflow = Join-Path $root 'n8n\workflows\si-sehat.json'
$urlFile = Join-Path $root 'URL_TUNNEL.txt'

if (-not (Test-Path $workflow)) {
    throw "File workflow tidak ada: $workflow"
}

New-Item -ItemType Directory -Force -Path (Split-Path $localDb) | Out-Null

Write-Host '1. Menghentikan n8n...'
docker stop $container | Out-Null
Start-Sleep -Seconds 3

Write-Host '2. Menyalin database...'
docker cp "${container}:${dbPath}" $localDb | Out-Null

Write-Host '3. Menulis workflow ke database...'
python (Join-Path $root 'n8n\patch-workflow-db.py') $localDb $workflow

Write-Host '4. Mengembalikan database...'
docker cp $localDb "${container}:${dbPath}"

Write-Host '5. Menyalakan n8n...'
docker start $container | Out-Null
Start-Sleep -Seconds 12

# docker cp membuat file milik root. n8n jalan sebagai user "node".
docker exec -u root $container sh -c "chown node:node $dbPath; chmod 664 $dbPath; rm -f ${dbPath}-wal ${dbPath}-shm"

Write-Host '6. Restart agar webhook didaftarkan ulang...'
docker restart $container | Out-Null
Start-Sleep -Seconds 25

$status = (docker inspect -f '{{.State.Status}}' $container)
Write-Host "n8n: $status"

if (Test-Path $urlFile) {
    $url = (Get-Content $urlFile -Raw).Trim()
    Write-Host ''
    Write-Host "Menguji: $url"

    $body = @{
        id_umkm = 'CEK-WORKFLOW'
        sumber_daya = 3
        kepemimpinan = 3
        lingkungan_kerja = 3
        nilai_organisasi = 3
        stabilitas = 3
        kinerja = 3
    } | ConvertTo-Json -Compress

    try {
        $res = Invoke-WebRequest -Uri $url -Method POST -ContentType 'application/json' `
            -Headers @{ Origin = 'https://health9.site.je' } -Body $body `
            -TimeoutSec 60 -UseBasicParsing
        Write-Host "Webhook: HTTP $($res.StatusCode) - BERHASIL"
    } catch {
        Write-Host "Webhook: GAGAL - $($_.Exception.Message)"
    }
}

Write-Host ''
Write-Host 'Selesai. Cek Telegram untuk pesan hasil prediksi.'
