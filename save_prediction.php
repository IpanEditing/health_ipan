<?php
ob_start();

mysqli_report(MYSQLI_REPORT_OFF);
date_default_timezone_set('Asia/Jakarta');

header("Access-Control-Allow-Origin: https://health9.site.je");
header("Access-Control-Allow-Methods: POST, GET, OPTIONS");
header("Access-Control-Allow-Headers: Content-Type, Authorization, X-Requested-With");
header("Content-Type: application/json; charset=UTF-8");

if ($_SERVER['REQUEST_METHOD'] === 'OPTIONS') {
    http_response_code(200);
    exit();
}

/** @var \mysqli $conn */
include 'config.php';

$data = json_decode(file_get_contents("php://input"), true);

if (!$data || !isset($data['id_umkm']) || !isset($data['total_skor']) || !isset($data['status'])) {
    ob_end_clean();
    http_response_code(400);
    echo json_encode([
        "status" => "error",
        "message" => "Data prediksi tidak lengkap"
    ]);
    exit();
}

$id_umkm   = trim($data['id_umkm']);
$total     = floatval($data['total_skor']);
$status    = trim($data['status']);
$sumber    = isset($data['sumber']) ? trim($data['sumber']) : 'webhook';

if ($sumber !== 'schedule') {
    $sumber = 'webhook';
}

$waktu = date('Y-m-d H:i:s');

$cek = mysqli_query($conn, "SHOW TABLES LIKE 'prediksi_log'");
if (!$cek || mysqli_num_rows($cek) === 0) {
    ob_end_clean();
    http_response_code(500);
    echo json_encode([
        "status" => "error",
        "message" => "Tabel prediksi_log belum ada. Import prediksi_log.sql lewat phpMyAdmin dulu."
    ]);
    exit();
}

$stmt = mysqli_prepare($conn,
    "INSERT INTO prediksi_log (id_umkm, total_skor, status, sumber, dibuat_pada)
     VALUES (?, ?, ?, ?, ?)"
);

if (!$stmt) {
    ob_end_clean();
    http_response_code(500);
    echo json_encode([
        "status" => "error",
        "message" => "Gagal menyiapkan query: " . mysqli_error($conn)
    ]);
    exit();
}

mysqli_stmt_bind_param($stmt, "sdsss", $id_umkm, $total, $status, $sumber, $waktu);

$execute = mysqli_stmt_execute($stmt);
$dbError = mysqli_error($conn);
$logId   = mysqli_insert_id($conn);

mysqli_stmt_close($stmt);
ob_end_clean();

if ($execute) {
    echo json_encode([
        "status" => "success",
        "message" => "Prediksi tersimpan di prediksi_log",
        "log_id" => $logId,
        "waktu" => $waktu
    ]);
} else {
    http_response_code(500);
    echo json_encode([
        "status" => "error",
        "message" => "Gagal menyimpan: " . $dbError
    ]);
}

mysqli_close($conn);
?>
