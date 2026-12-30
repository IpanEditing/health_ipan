<?php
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

// Nama faktor yang sama persis dengan pertanyaan di halaman asesmen.
$LABEL = [
    'OV' => 'Organizational Values',
    'IR' => 'Institutional Resources',
    'OS' => 'Operational Stability',
    'EP' => 'Economic Performance',
    'QW' => 'Quality of Workplace',
    'LI' => 'Leader Involvement',
];

if (!isset($_GET['id_user'])) {
    http_response_code(400);
    echo json_encode([
        "status" => "error",
        "message" => "Parameter id_user tidak ditemukan"
    ]);
    exit();
}

$id_user = intval($_GET['id_user']);

$stmt = mysqli_prepare($conn, "
SELECT
    id_asesmen,
    total_score,
    status,
    ov_score,
    li_score,
    ir_score,
    ep_score,
    os_score,
    qw_score,
    tanggal_asesmen
FROM asesmen
WHERE id_user = ?
ORDER BY id_asesmen DESC
");
mysqli_stmt_bind_param($stmt, "i", $id_user);
mysqli_stmt_execute($stmt);
$result = mysqli_stmt_get_result($stmt);

if (!$result) {
    echo json_encode([
        "status" => "error",
        "message" => mysqli_error($conn)
    ]);
    exit();
}

$history = [];

while ($row = mysqli_fetch_assoc($result)) {
    $mentah = [
        'OV' => $row['ov_score'],
        'IR' => $row['ir_score'],
        'OS' => $row['os_score'],
        'EP' => $row['ep_score'],
        'QW' => $row['qw_score'],
        'LI' => $row['li_score'],
    ];

    $factors = [];
    foreach ($mentah as $kode => $nilai) {
        if (floatval($nilai) > 0) {
            $factors[] = [
                "name" => $LABEL[$kode],
                "code" => $kode,
                "score" => round(floatval($nilai), 2),
            ];
        }
    }

    $history[] = [
        "id_asesmen" => intval($row['id_asesmen']),
        "total_score" => round(floatval($row['total_score']), 2),
        "status" => $row['status'],
        "tanggal_asesmen" => $row['tanggal_asesmen'],
        "factors" => $factors,
    ];
}

echo json_encode($history);

mysqli_close($conn);
?>
