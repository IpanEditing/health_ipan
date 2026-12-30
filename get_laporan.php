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

function aman_query($conn, $sql) {
    $q = mysqli_query($conn, $sql);
    $baris = [];

    if ($q) {
        while ($r = mysqli_fetch_assoc($q)) {
            $baris[] = $r;
        }
        mysqli_free_result($q);
    }

    return $baris;
}

// T5 — ringkasan skor asesmen per kategori usaha.
$per_kategori = aman_query($conn, "
    SELECT
        us.kategori,
        COUNT(*) AS jumlah_asesmen,
        ROUND(AVG(a.total_score), 2) AS rata_skor,
        MIN(a.total_score) AS skor_min,
        MAX(a.total_score) AS skor_max
    FROM asesmen a
    INNER JOIN usaha us ON a.id_user = us.id_user
    GROUP BY us.kategori
    HAVING AVG(a.total_score) >= 40
    ORDER BY rata_skor DESC
");

// T6 — ringkasan prediksi per sumber (webhook / schedule).
$per_sumber = aman_query($conn, "
    SELECT
        sumber,
        COUNT(*) AS jumlah_prediksi,
        ROUND(AVG(total_skor), 2) AS rata_skor
    FROM prediksi_log
    GROUP BY sumber
    ORDER BY jumlah_prediksi DESC
");

// T1 — 5 asesmen teratas.
$teratas = aman_query($conn, "
    SELECT us.nama_usaha, us.kategori, a.total_score, a.status
    FROM asesmen a
    INNER JOIN usaha us ON a.id_user = us.id_user
    ORDER BY a.total_score DESC
    LIMIT 5
");

// T4 — UMKM yang belum punya asesmen.
$tanpa_asesmen = aman_query($conn, "
    SELECT us.nama_usaha, us.kategori
    FROM usaha us
    LEFT JOIN asesmen a ON a.id_user = us.id_user
    GROUP BY us.nama_usaha, us.kategori
    HAVING COUNT(a.id_asesmen) = 0
    ORDER BY us.nama_usaha
    LIMIT 5
");

ob_end_clean();
echo json_encode([
    "status" => "success",
    "per_kategori" => $per_kategori,
    "per_sumber" => $per_sumber,
    "teratas" => $teratas,
    "tanpa_asesmen" => $tanpa_asesmen,
]);

mysqli_close($conn);
?>
