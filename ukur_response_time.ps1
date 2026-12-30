# Mengukur response time webhook prediksi n8n.
#
# Cara pakai:
#   powershell -ExecutionPolicy Bypass -File scripts\ukur_response_time.ps1
#   powershell -ExecutionPolicy Bypass -File scripts\ukur_response_time.ps1 -Url https://xxx.trycloudflare.com/webhook/predict

param(
    [string]$Url = 'http://localhost:5678/webhook/predict',
    [int]$Count = 10
)

$body = @{
    id_umkm = 'BENCHMARK'
    sumber_daya = 3
    kepemimpinan = 3
    lingkungan_kerja = 3
    nilai_organisasi = 3
    stabilitas = 3
    kinerja = 3
} | ConvertTo-Json -Compress

$times = @()
$gagal = 0

Write-Host "Mengukur $Count request ke: $Url"
Write-Host ''

for ($i = 1; $i -le $Count; $i++) {
    $sw = [System.Diagnostics.Stopwatch]::StartNew()

    try {
        $response = Invoke-WebRequest -Uri $Url -Method POST `
            -ContentType 'application/json' `
            -Headers @{ Origin = 'https://health9.site.je' } `
            -Body $body -TimeoutSec 30 -UseBasicParsing
        $sw.Stop()

        if ($response.StatusCode -eq 200) {
            $times += $sw.Elapsed.TotalMilliseconds
            Write-Host ("  {0,2}. {1,8:N1} ms  HTTP {2}" -f $i, $times[-1], $response.StatusCode)
        } else {
            $gagal++
            Write-Host ("  {0,2}. HTTP {1}" -f $i, $response.StatusCode)
        }
    } catch {
        $sw.Stop()
        $gagal++
        Write-Host ("  {0,2}. GAGAL: {1}" -f $i, $_.Exception.Message)
    }
}

Write-Host ''

if ($times.Count -eq 0) {
    Write-Host 'Tidak ada pengukuran berhasil.'
    exit 1
}

$m = $times | Measure-Object -Average -Minimum -Maximum

Write-Host ('Berhasil      : {0}/{1}' -f $times.Count, $Count)
Write-Host ('Minimum       : {0:N1} ms' -f $m.Minimum)
Write-Host ('Rata-rata     : {0:N1} ms' -f $m.Average)
Write-Host ('Maksimum      : {0:N1} ms' -f $m.Maximum)
Write-Host ('Target modul  : < 500 ms')
Write-Host ('Status        : ' + $(if ($m.Average -lt 500) { 'TERCAPAI' } else { 'belum tercapai' }))

if ($gagal -gt 0) {
    Write-Host ("Gagal         : {0}x" -f $gagal)
}
