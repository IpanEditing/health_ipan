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

$stmt = mysqli_prepare($conn, "SELECT 
            a.id_asesmen, 
            a.id_user, 
            a.total_score, 
            a.status, 
            a.ov_score, 
            a.li_score, 
            a.ir_score, 
            a.ep_score, 
            a.os_score, 
            a.qw_score,
            u.username AS nama_user
          FROM asesmen a
          JOIN users u ON a.id_user = u.id_user
          ORDER BY a.id_asesmen DESC");

if (!$stmt) {
    http_response_code(500);
    echo json_encode([
        "status" => "error",
        "message" => "Gagal membuat prepared statement: " . mysqli_error($conn)
    ]);
    exit;
}

mysqli_stmt_execute($stmt);
$result = mysqli_stmt_get_result($stmt);

$data_asesmen = [];

if ($result) {
    while ($row = mysqli_fetch_assoc($result)) {
        $row['id_asesmen'] = intval($row['id_asesmen']);
        $row['id_user'] = intval($row['id_user']);
        $row['total_score'] = floatval($row['total_score']);
        $row['ov_score'] = floatval($row['ov_score']);
        $row['li_score'] = floatval($row['li_score']);
        $row['ir_score'] = floatval($row['ir_score']);
        $row['ep_score'] = floatval($row['ep_score']);
        $row['os_score'] = floatval($row['os_score']);
        $row['qw_score'] = floatval($row['qw_score']);
        
        $data_asesmen[] = $row;
    }
    
    echo json_encode([
        "status" => "success",
        "data" => $data_asesmen
    ]);
} else {
    echo json_encode([
        "status" => "error",
        "message" => "Gagal mengambil data: " . mysqli_error($conn)
    ]);
}

mysqli_stmt_close($stmt);
mysqli_close($conn);
?>
