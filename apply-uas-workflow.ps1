# Pasang workflow "si-sehat UAS" ke n8n Docker.
# Cara pakai:
#   powershell -ExecutionPolicy Bypass -File n8n\apply-uas-workflow.ps1

param(
    [string]$WorkflowFile = 'n8n\workflows\si-sehat-uas.json'
)

$ErrorActionPreference = 'Stop'

$root = Split-Path -Parent $PSScriptRoot
$container = 'n8n'
$dbPath = '/home/node/.n8n/database.sqlite'
$localDb = Join-Path $env:TEMP 'opencode\n8n-uas\database.sqlite'
$workflow = Join-Path $root $WorkflowFile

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

# docker cp membuat file milik root; n8n jalan sebagai user "node".
docker exec -u root $container sh -c "chown node:node $dbPath; chmod 664 $dbPath; rm -f ${dbPath}-wal ${dbPath}-shm"

Write-Host '6. Restart agar perubahan terbaca...'
docker restart $container | Out-Null
Start-Sleep -Seconds 25

$status = (docker inspect -f '{{.State.Status}}' $container)
Write-Host "n8n: $status"
Write-Host ''
Write-Host 'Selesai. Buka http://localhost:5678/workflow/RFpJTkVe7rCQ1vXQ'
Write-Host 'Lalu klik Execute Workflow, dan cek chat Telegram Anda.'
