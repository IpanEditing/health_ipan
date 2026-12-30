<?php
header("Content-Type: application/json; charset=UTF-8");

/** @var mysqli $conn */
include 'config.php';

$user_id = isset($_GET['user_id']) ? intval($_GET['user_id']) : 0;

if ($user_id <= 0) {
    http_response_code(400);
    echo json_encode(["status" => "error", "message" => "ID user tidak valid"]);
    mysqli_close($conn);
    exit;
}

$stmt = mysqli_prepare(
    $conn,
    "SELECT * FROM assessment WHERE user_id = ? ORDER BY tanggal DESC LIMIT 1"
);
mysqli_stmt_bind_param($stmt, "i", $user_id);
mysqli_stmt_execute($stmt);
$result = mysqli_stmt_get_result($stmt);

if ($row = mysqli_fetch_assoc($result)) {
    echo json_encode([
        "status" => "success",
        "data" => $row
    ]);
} else {
    echo json_encode(["status" => "error", "message" => "Belum ada data asesmen"]);
}

mysqli_stmt_close($stmt);
mysqli_close($conn);
?>
