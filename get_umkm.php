<?php
ob_start();

header("Access-Control-Allow-Origin: https://health9.site.je");
header("Access-Control-Allow-Methods: GET, POST, OPTIONS");
header("Access-Control-Allow-Headers: Content-Type, Authorization, X-Requested-With");
header("Content-Type: application/json; charset=UTF-8");

if ($_SERVER['REQUEST_METHOD'] === 'OPTIONS') {
    http_response_code(200);
    exit();
}

include 'config.php';

// LEFT JOIN: UMKM yang baru mengisi profil tetap muncul walaupun
// belum mengisi asesmen. Asesmen yang dipakai adalah yang terakhir.
$stmt = mysqli_prepare($conn, "SELECT 
            us.id_usaha AS id,
            us.nama_usaha,
            us.kategori,
            us.posisi AS role,
            a.status,
            a.total_score,
            a.ov_score,
            a.ir_score,
            a.os_score,
            a.ep_score,
            a.li_score,
            a.qw_score
          FROM usaha us
          LEFT JOIN asesmen a ON a.id_asesmen = (
              SELECT MAX(a2.id_asesmen) FROM asesmen a2 WHERE a2.id_user = us.id_user
          )
          ORDER BY a.id_asesmen DESC, us.id_usaha DESC");

if (!$stmt) {
    ob_end_clean();
    http_response_code(500);
    echo json_encode(["status" => "error", "message" => "Gagal membuat prepared statement"]);
    exit;
}

mysqli_stmt_execute($stmt);
$result = mysqli_stmt_get_result($stmt);
$response_data = [];

if ($result) {
    while ($row = mysqli_fetch_assoc($result)) {
        $factors = [];
        $daftar = [
            ["Organizational Values", "OV", $row['ov_score']],
            ["Institutional Resources", "IR", $row['ir_score']],
            ["Operational Stability", "OS", $row['os_score']],
            ["Economic Performance", "EP", $row['ep_score']],
            ["Leader Involvement", "LI", $row['li_score']],
            ["Quality of Workplace", "QW", $row['qw_score']],
        ];
        foreach ($daftar as $f) {
            if (floatval($f[2]) > 0) {
                $factors[] = [
                    "name" => $f[0],
                    "code" => $f[1],
                    "score" => round(floatval($f[2]), 2),
                ];
            }
        }

        $response_data[] = [
            "id" => intval($row['id']),
            "nama_usaha" => $row['nama_usaha'] ? $row['nama_usaha'] : "UMKM Tanpa Nama",
            "kategori" => $row['kategori'] ? $row['kategori'] : "Lainnya",
            "role" => $row['role'] ? $row['role'] : "Pemilik",
            "status" => $row['status'] ? $row['status'] : "Belum Ada Asesmen",
            "total_score" => floatval($row['total_score']),
            "factors" => $factors
        ];
    }
    
    ob_end_clean();
    echo json_encode($response_data);
} else {
    ob_end_clean();
    echo json_encode([]);
}

mysqli_stmt_close($stmt);
mysqli_close($conn);
?>
