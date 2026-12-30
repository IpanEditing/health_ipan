<?php
header("Access-Control-Allow-Origin: https://health9.site.je");
header("Access-Control-Allow-Methods: POST, OPTIONS");
header("Access-Control-Allow-Headers: Content-Type, Authorization, X-Requested-With");
header("Content-Type: application/json; charset=UTF-8");

if ($_SERVER['REQUEST_METHOD'] === 'OPTIONS') {
    http_response_code(200);
    exit();
}

/** @var \mysqli $conn */
include 'config.php';

$data = json_decode(file_get_contents("php://input"), true);

if (isset($data['id_user'])) {
    $id_user      = intval($data['id_user']);
    $nama_usaha   = trim($data['namaUsaha'] ?? $data['nama_usaha'] ?? '');
    $kategori     = trim($data['kategori'] ?? '');
    $jenis_usaha  = trim($data['jenisUsaha'] ?? $data['jenis_usaha'] ?? '');
    $lama_usaha   = intval($data['lamaUsaha'] ?? $data['lama_usaha'] ?? 0);
    $usia_pemilik = intval($data['usia'] ?? $data['usia_pemilik'] ?? 0);
    $posisi       = trim($data['role'] ?? $data['posisi'] ?? '');

    $stmt = mysqli_prepare($conn, "UPDATE usaha SET 
                nama_usaha = ?, 
                kategori = ?, 
                jenis_usaha = ?, 
                lama_usaha = ?, 
                usia_pemilik = ?, 
                posisi = ? 
              WHERE id_user = ?");
    mysqli_stmt_bind_param($stmt, "sssiisi", $nama_usaha, $kategori, $jenis_usaha, $lama_usaha, $usia_pemilik, $posisi, $id_user);

    if (mysqli_stmt_execute($stmt)) {
        echo json_encode(["status" => "success", "message" => "Profil usaha berhasil diperbarui."]);
    } else {
        echo json_encode(["status" => "error", "message" => mysqli_stmt_error($stmt)]);
    }
    
    mysqli_stmt_close($stmt);
} else {
    echo json_encode(["status" => "error", "message" => "ID User tidak ditemukan."]);
}

mysqli_close($conn);
?>
