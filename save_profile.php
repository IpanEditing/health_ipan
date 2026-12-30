<?php
ob_start();

header("Access-Control-Allow-Origin: https://health9.site.je");
header("Access-Control-Allow-Methods: POST, GET, OPTIONS");
header("Access-Control-Allow-Headers: Content-Type, Authorization, X-Requested-With");
header("Content-Type: application/json; charset=UTF-8");

if ($_SERVER['REQUEST_METHOD'] === 'OPTIONS') {
    http_response_code(200);
    exit();
}

include 'config.php';

$data = json_decode(file_get_contents("php://input"), true);

if (isset($data['id_user'])) {

    $id_user       = intval($data['id_user']);
    $nama          = trim($data['nama'] ?? '');
    
    if (!empty($nama)) {
        $stmt = mysqli_prepare($conn, "UPDATE users SET username = ? WHERE id_user = ?");
        mysqli_stmt_bind_param($stmt, "si", $nama, $id_user);
        mysqli_stmt_execute($stmt);
        mysqli_stmt_close($stmt);
    }
    
    $nama_usaha    = trim($data['nama_usaha'] ?? $data['namaUsaha'] ?? '');
    $kategori      = trim($data['kategori'] ?? '');
    $jenis_usaha   = trim($data['jenis_usaha'] ?? $data['jenisUsaha'] ?? '');
    $lama_usaha    = intval($data['lama_usaha'] ?? $data['lamaUsaha'] ?? 0);
    $usia_pemilik  = intval($data['usia_pemilik'] ?? $data['usia'] ?? 0);
    $posisi        = trim($data['posisi'] ?? $data['role'] ?? '');
    $jenis_kelamin = trim($data['jenis_kelamin'] ?? $data['gender'] ?? '');

    // Cek apakah data usaha untuk id_user ini sudah ada
    $check_stmt = mysqli_prepare($conn, "SELECT id_usaha FROM usaha WHERE id_user = ?");
    mysqli_stmt_bind_param($check_stmt, "i", $id_user);
    mysqli_stmt_execute($check_stmt);
    $check = mysqli_stmt_get_result($check_stmt);
    
    $is_update = false;
    if ($check && mysqli_num_rows($check) > 0) {
        $is_update = true;
    }
    mysqli_stmt_close($check_stmt);

    if ($is_update) {
        $stmt = mysqli_prepare($conn, "UPDATE usaha SET 
                    nama_usaha=?, 
                    kategori=?, 
                    jenis_usaha=?, 
                    lama_usaha=?, 
                    usia_pemilik=?, 
                    posisi=?, 
                    jenis_kelamin=? 
                  WHERE id_user=?");
        mysqli_stmt_bind_param($stmt, "sssiissi", $nama_usaha, $kategori, $jenis_usaha, $lama_usaha, $usia_pemilik, $posisi, $jenis_kelamin, $id_user);
        $execute_query = mysqli_stmt_execute($stmt);
    } else {
        $stmt = mysqli_prepare($conn, "INSERT INTO usaha (id_user, nama_usaha, kategori, jenis_usaha, lama_usaha, usia_pemilik, posisi, jenis_kelamin) 
                  VALUES (?, ?, ?, ?, ?, ?, ?, ?)");
        mysqli_stmt_bind_param($stmt, "issiiiss", $id_user, $nama_usaha, $kategori, $jenis_usaha, $lama_usaha, $usia_pemilik, $posisi, $jenis_kelamin);
        $execute_query = mysqli_stmt_execute($stmt);
    }

    $db_error = mysqli_error($conn);
    mysqli_stmt_close($stmt);

    ob_end_clean(); 

    if ($execute_query) {
        echo json_encode([
            "status" => "success",
            "message" => "Profil usaha berhasil disimpan ke database"
        ]);
    } else {
        echo json_encode([
            "status" => "error",
            "message" => "Gagal SQL: " . $db_error
        ]);
    }
} else {
    ob_end_clean();
    echo json_encode([
        "status" => "error",
        "message" => "ID User tidak terbaca oleh sistem"
    ]);
}

mysqli_close($conn);
?>
