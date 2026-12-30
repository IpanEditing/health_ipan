<?php
ob_start();

mysqli_report(MYSQLI_REPORT_OFF);

header("Access-Control-Allow-Origin: https://health9.site.je");
header("Access-Control-Allow-Methods: GET, POST, OPTIONS");
header("Access-Control-Allow-Headers: Content-Type, Authorization, X-Requested-With");
header("Content-Type: application/json; charset=UTF-8");

if ($_SERVER['REQUEST_METHOD'] === 'OPTIONS') {
    http_response_code(200);
    exit();
}

/** @var \mysqli $conn */
include 'config.php';

// Pastikan tabel sudah di-import lewat phpMyAdmin.
$cek = mysqli_query($conn, "SHOW TABLES LIKE 'prediksi_log'");
if (!$cek || mysqli_num_rows($cek) === 0) {
    ob_end_clean();
    http_response_code(500);
    echo json_encode([
        "status" => "error",
        "message" => "Tabel prediksi_log belum ada. Import file prediksi_log.sql lewat phpMyAdmin dulu."
    ]);
    exit();
}

$sumber = isset($_GET['sumber']) ? trim($_GET['sumber']) : '';
$limit  = isset($_GET['limit']) ? intval($_GET['limit']) : 50;
if ($limit < 1 || $limit > 500) $limit = 50;

$where = "";
$param = "";
if ($sumber === 'webhook' || $sumber === 'schedule') {
    $where = "WHERE sumber = ?";
    $param = $sumber;
}

$sql = "SELECT log_id, id_umkm, total_skor, status, sumber, dibuat_pada
        FROM prediksi_log
        $where
        ORDER BY log_id DESC
        LIMIT $limit";

$stmt = mysqli_prepare($conn, $sql);

if (!$stmt) {
    ob_end_clean();
    http_response_code(500);
    echo json_encode([
        "status" => "error",
        "message" => "Gagal menyiapkan query: " . mysqli_error($conn)
    ]);
    exit();
}

if ($param !== "") {
    mysqli_stmt_bind_param($stmt, "s", $param);
}

mysqli_stmt_execute($stmt);
$result = mysqli_stmt_get_result($stmt);

$rows = [];
while ($row = mysqli_fetch_assoc($result)) {
    $rows[] = [
        "log_id" => intval($row['log_id']),
        "id_umkm" => $row['id_umkm'],
        "total_skor" => floatval($row['total_skor']),
        "status" => $row['status'],
        "sumber" => $row['sumber'],
        "dibuat_pada" => $row['dibuat_pada'],
    ];
}
mysqli_stmt_close($stmt);

$ringkasan = [];
$ring = mysqli_query($conn,
    "SELECT status, COUNT(*) AS jumlah, ROUND(AVG(total_skor), 2) AS rata_skor
     FROM prediksi_log
     GROUP BY status
     ORDER BY jumlah DESC"
);

if ($ring) {
    while ($r = mysqli_fetch_assoc($ring)) {
        $ringkasan[] = [
            "status" => $r['status'],
            "jumlah" => intval($r['jumlah']),
            "rata_skor" => floatval($r['rata_skor']),
        ];
    }
}

ob_end_clean();
echo json_encode([
    "status" => "success",
    "jumlah_baris" => count($rows),
    "data" => $rows,
    "ringkasan" => $ringkasan,
]);

mysqli_close($conn);
?>
