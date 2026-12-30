<?php
// ==========================================
// CORS HEADER
// ==========================================
header("Access-Control-Allow-Origin: https://health9.site.je");
header("Access-Control-Allow-Headers: Content-Type, Access-Control-Allow-Headers, Authorization, X-Requested-With");
header("Access-Control-Allow-Methods: POST, GET, OPTIONS, DELETE");

if ($_SERVER['REQUEST_METHOD'] === 'OPTIONS') {
    http_response_code(200);
    exit(0);
}

// ==========================================
// KONEKSI DATABASE MYSQL INFINITYFREE
// ==========================================
// Kredensial TIDAK disimpan di file ini (agar aman di repository).
//
// Urutan sumber kredensial:
//   1. config.local.php  (file lokal, tidak di-commit, lihat config.local.example.php)
//   2. Environment variable DB_HOST / DB_USER / DB_PASS / DB_NAME
//
// Di InfinityFree: buat config.local.php di folder yang sama dengan file ini.
// Jangan pernah commit config.local.php.

$host = "localhost";
$user = "";
$pass = "";
$db   = "";

$localConfig = __DIR__ . "/config.local.php";
if (is_file($localConfig)) {
    require $localConfig;
}

$envHost = getenv("DB_HOST");
$envUser = getenv("DB_USER");
$envPass = getenv("DB_PASS");
$envName = getenv("DB_NAME");

if ($envHost !== false && $envHost !== "") { $host = $envHost; }
if ($envUser !== false && $envUser !== "") { $user = $envUser; }
if ($envPass !== false) { $pass = $envPass; }
if ($envName !== false && $envName !== "") { $db = $envName; }

if ($user === "" || $db === "") {
    header("HTTP/1.1 500 Internal Server Error");
    header("Content-Type: application/json; charset=UTF-8");
    echo json_encode([
        "status" => "error",
        "message" => "Kredensial database belum dikonfigurasi. Buat config.local.php di folder api-sisehat."
    ]);
    exit;
}

// PHP 8 melempar exception saat koneksi gagal. Matikan dulu supaya
// bisa ditampilkan pesan error yang jelas, bukan halaman kosong.
mysqli_report(MYSQLI_REPORT_OFF);

$conn = false;
$lastError = "";

// Coba host dari config.local.php, lalu localhost/127.0.0.1 sebagai cadangan.
// Di InfinityFree, "localhost" sering lebih reliable dari hostname panel.
$daftarHost = array_values(array_unique([$host, "localhost", "127.0.0.1"]));

foreach ($daftarHost as $h) {
    $conn = @mysqli_connect($h, $user, $pass, $db);
    if ($conn) {
        $host = $h;
        break;
    }
    $lastError = mysqli_connect_error();
}

if (!$conn) {
    header("HTTP/1.1 500 Internal Server Error");
    header("Content-Type: application/json; charset=UTF-8");
    echo json_encode([
        "status" => "error",
        "message" => "Gagal terhubung ke MySQL Hosting: " . $lastError
    ]);
    exit;
}

mysqli_set_charset($conn, "utf8");
?>
