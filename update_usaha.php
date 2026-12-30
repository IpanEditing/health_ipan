<?php
header("Access-Control-Allow-Origin: https://health9.site.je");
header("Access-Control-Allow-Headers: Content-Type, Access-Control-Allow-Headers, Authorization, X-Requested-With");
header("Access-Control-Allow-Methods: POST, OPTIONS");
header("Content-Type: application/json; charset=UTF-8");

if ($_SERVER['REQUEST_METHOD'] === 'OPTIONS') {
    http_response_code(200);
    exit(0);
}

/** @var mysqli $conn */
include 'config.php';

// Ambil data JSON dari React
$data = json_decode(file_get_contents("php://input"), true);

if ($data && isset($data['id_user'])) {
    $id_user      = intval($data['id_user']);
    $nama_usaha   = trim($data['nama_usaha'] ?? '');
    $jenis_usaha  = trim($data['jenis_usaha'] ?? '');
    $lama_usaha   = intval($data['lama_usaha'] ?? 0);
    $usia_pemilik = intval($data['usia_pemilik'] ?? 0);
    $posisi       = trim($data['posisi'] ?? '');
    $jenis_kelamin = trim($data['jenis_kelamin'] ?? '');

    $stmt = mysqli_prepare($conn, "INSERT INTO usaha (id_user, nama_usaha, jenis_usaha, lama_usaha, usia_pemilik, posisi, jenis_kelamin) 
              VALUES (?, ?, ?, ?, ?, ?, ?)");
    mysqli_stmt_bind_param($stmt, "issiiis", $id_user, $nama_usaha, $jenis_usaha, $lama_usaha, $usia_pemilik, $posisi, $jenis_kelamin);

    if (mysqli_stmt_execute($stmt)) {
        echo json_encode(["status" => "success", "message" => "Data usaha berhasil ditambahkan"]);
    } else {
        echo json_encode(["status" => "error", "message" => mysqli_stmt_error($stmt)]);
    }
    mysqli_stmt_close($stmt);
} else {
    echo json_encode(["status" => "error", "message" => "Data input kosong atau ID user tidak ditemukan"]);
}

mysqli_close($conn);
?>
