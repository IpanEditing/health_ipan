# ==========================================================
# MULAI: n8n + Cloudflare Tunnel + build frontend
# ==========================================================
# Cara pakai paling mudah:
#   klik dua kali file MULAI_DI_SINI.bat di folder health
#
# Opsi:
#   -Build      : build ulang folder dist setelah tunnel siap
#   -NewTunnel  : paksa buat URL tunnel baru
# ==========================================================

param(
    [switch]$Build,
    [switch]$NewTunnel
)

$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$containerName = 'n8n-quick-tunnel'
$network = 'health-n8n_default'
$urlFile = Join-Path $root 'URL_TUNNEL.txt'

function Get-DockerLogs([string]$name) {
    # cmd dipakai agar stderr Docker tidak dianggap error oleh PowerShell
    return (cmd /c "docker logs $name 2>&1")
}

function Get-TunnelUrl([string]$name) {
    $log = Get-DockerLogs $name
    $found = [regex]::Matches($log, 'https://[a-z0-9-]+\.trycloudflare\.com')
    if ($found.Count -gt 0) {
        return $found[$found.Count - 1].Value
    }
    return $null
}

function Ensure-Docker {
    cmd /c "docker info >nul 2>&1"
    if ($LASTEXITCODE -eq 0) { return }

    Write-Host 'Docker belum menyala. Menyalakan Docker Desktop...' -ForegroundColor Yellow

    $candidates = @(
        "$env:LOCALAPPDATA\Programs\DockerDesktop\Docker Desktop.exe",
        "C:\Program Files\Docker\Docker\Docker Desktop.exe"
    )
    $exe = $candidates | Where-Object { Test-Path $_ } | Select-Object -First 1

    if (-not $exe) {
        Write-Host 'Docker Desktop tidak ditemukan.' -ForegroundColor Red
        Write-Host 'Buka Docker Desktop secara manual, lalu jalankan file ini lagi.'
        exit 1
    }

    Start-Process $exe | Out-Null

    for ($i = 0; $i -lt 60; $i++) {
        Start-Sleep -Seconds 3
        cmd /c "docker info >nul 2>&1"
        if ($LASTEXITCODE -eq 0) {
            Write-Host 'Docker siap.' -ForegroundColor Green
            return
        }
        Write-Host "  menunggu Docker... ($($i + 1))"
    }

    Write-Host 'Docker belum siap setelah 3 menit.' -ForegroundColor Red
    Write-Host 'Buka Docker Desktop manual, tunggu sampai hijau, lalu jalankan lagi.'
    exit 1
}

Write-Host ''
Write-Host '============================================' -ForegroundColor Cyan
Write-Host '  MULAI: n8n + tunnel + build frontend' -ForegroundColor Cyan
Write-Host '============================================' -ForegroundColor Cyan
Write-Host ''

Ensure-Docker

# Pastikan n8n hidup
$n8nStatus = (cmd /c "docker inspect -f {{.State.Status}} n8n 2>nul")
if ($n8nStatus -ne 'running') {
    Write-Host 'Menyalakan n8n...'
    Push-Location $root
    docker compose -f docker-compose.n8n.yml up -d
    Pop-Location
    Start-Sleep -Seconds 8
} else {
    Write-Host 'n8n sudah berjalan.' -ForegroundColor Green
}

# Uji webhook dari DALAM container n8n.
# Windows sering menyimpan cache DNS negatif untuk hostname trycloudflare,
# sehingga tes dari PowerShell bisa gagal walau tunnel sebenarnya hidup.
function Test-WebhookFromContainer([string]$url) {
    $checker = Join-Path $root 'scripts\tunnel-check.cjs'

    docker cp $checker n8n:/tmp/tunnel-check.cjs 2>&1 | Out-Null

    $out = (docker exec n8n node /tmp/tunnel-check.cjs $url 2>&1 | Out-String).Trim()
    return $out
}

# Pakai ulang tunnel hanya kalau benar-benar masih bisa dipakai.
$url = $null
$tunnelStatus = (cmd /c "docker inspect -f {{.State.Status}} $containerName 2>nul")

if ($tunnelStatus -eq 'running' -and -not $NewTunnel) {
    $calonUrl = Get-TunnelUrl $containerName
    if ($calonUrl) {
        $hasilTes = Test-WebhookFromContainer "$calonUrl/webhook/predict"
        if ($hasilTes -match 'HTTP 200') {
            $url = $calonUrl
            Write-Host "Tunnel masih aktif, memakai URL yang ada." -ForegroundColor Green
        } else {
            Write-Host 'Tunnel terlihat aktif tetapi sudah tidak merespon. Membuat tunnel baru...' -ForegroundColor Yellow
            Write-Host "  alasan: $($hasilTes.Substring(0, [Math]::Min(160, $hasilTes.Length)))"
        }
    }
}

if (-not $url) {
    Write-Host 'Menyalakan tunnel Cloudflare...'
    cmd /c "docker rm -f $containerName >nul 2>&1" | Out-Null
    docker run -d --restart unless-stopped --network $network --name $containerName `
        cloudflare/cloudflared:latest tunnel --no-autoupdate --url http://n8n:5678 | Out-Null

    Write-Host 'Menunggu URL tunnel...'
    for ($i = 0; $i -lt 30; $i++) {
        Start-Sleep -Seconds 2
        $url = Get-TunnelUrl $containerName
        if ($url) { break }
    }

    if (-not $url) {
        Write-Host 'GAGAL mendapat URL. Cek log:' -ForegroundColor Red
        Get-DockerLogs $containerName | Write-Host
        exit 1
    }

    # Jangan langsung tanya DNS: beri waktu agar record Cloudflare tersedia.
    # Kalau ditanya terlalu cepat, router/ISP bisa menyimpan cache "domain tidak ada".
    Write-Host 'Menunggu DNS siap (60 detik)...'
    Start-Sleep -Seconds 60
}

$webhook = "$url/webhook/predict"

# Simpan URL ke file agar mudah dilihat lagi
Set-Content -LiteralPath $urlFile -Value $webhook -Encoding UTF8

# Tulis .env.production
$envPath = Join-Path $root '.env.production'
@(
    '# URL webhook n8n untuk build produksi (Cloudflare Quick Tunnel).',
    '# URL trycloudflare berubah setiap tunnel dijalankan ulang.',
    "# Digenerate: $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')",
    "VITE_N8N_WEBHOOK_URL=$webhook"
) | Set-Content -LiteralPath $envPath -Encoding UTF8

Write-Host ''
Write-Host '--------------------------------------------' -ForegroundColor Cyan
Write-Host "URL : $webhook" -ForegroundColor Green
Write-Host '--------------------------------------------' -ForegroundColor Cyan
Write-Host ''

# Uji webhook dari container (bukan dari Windows).
$ok = $false
for ($i = 1; $i -le 8; $i++) {
    $hasilTes = Test-WebhookFromContainer $webhook

    if ($hasilTes -match 'HTTP 200') {
        Write-Host "Tes webhook: HTTP 200 (berhasil)" -ForegroundColor Green
        $ok = $true
        break
    }

    Write-Host "  percobaan $i belum berhasil..."
    if ($i -lt 8) { Start-Sleep -Seconds 15 }
}

if (-not $ok) {
    Write-Host ''
    Write-Host 'Tes webhook belum berhasil. Cek log tunnel:' -ForegroundColor Yellow
    Get-DockerLogs $containerName | Select-Object -Last 10 | Write-Host
    Write-Host 'Kalau muncul "Tunnel not found", jalankan lagi dengan -NewTunnel.'
}

if ($Build) {
    Write-Host ''
    Write-Host 'Build ulang frontend...'
    Push-Location $root
    cmd /c "npm run build 2>&1"
    $buildExit = $LASTEXITCODE
    Pop-Location
    if ($buildExit -ne 0) {
        Write-Host 'Build GAGAL. Periksa pesan di atas.' -ForegroundColor Red
        exit 1
    }
    Write-Host ''
    Write-Host '============================================' -ForegroundColor Green
    Write-Host '  SELESAI' -ForegroundColor Green
    Write-Host '============================================' -ForegroundColor Green
    Write-Host 'Langkah berikutnya:'
    Write-Host '  1. Buka folder dist\'
    Write-Host '  2. Upload isinya ke /htdocs/ di InfinityFree'
    Write-Host '  3. Buka https://health9.site.je/prediksi'
    Write-Host ''
    Write-Host "URL tersimpan juga di: $urlFile"
}
