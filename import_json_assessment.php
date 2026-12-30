<?php
header("Access-Control-Allow-Origin: https://health9.site.je");
header("Access-Control-Allow-Methods: POST, OPTIONS");
header("Access-Control-Allow-Headers: Content-Type, Authorization, X-Requested-With");
header("Content-Type: application/json; charset=UTF-8");

if ($_SERVER['REQUEST_METHOD'] === 'OPTIONS') {
    http_response_code(200);
    exit(0);
}

include 'config.php';

$data = json_decode(file_get_contents("php://input"), true);

if (!$data || !isset($data['id_user'])) {
    echo json_encode(["status" => "error", "message" => "ID user tidak ditemukan"]);
    exit;
}

$id_user = intval($data['id_user']);
$username = isset($data['username']) ? trim($data['username']) : '';
$nama_usaha = isset($data['nama_usaha']) ? trim($data['nama_usaha']) : '';
$kategori = isset($data['kategori']) ? trim($data['kategori']) : '';

// Ambil atau buat user dummy untuk data yang perlu di-import
$dummy_username = 'user_' . $id_user;
$dummy_password = password_hash('password_default_' . $id_user, PASSWORD_BCRYPT);

$stmt = mysqli_prepare($conn, "INSERT IGNORE INTO users (id_user, username, password) VALUES (?, ?, ?)");
mysqli_stmt_bind_param($stmt, "iss", $id_user, $dummy_username, $dummy_password);
mysqli_stmt_execute($stmt);
mysqli_stmt_close($stmt);

// Cek apakah usaha sudah ada
$stmt = mysqli_prepare($conn, "SELECT id_user FROM usaha WHERE id_user = ?");
mysqli_stmt_bind_param($stmt, "i", $id_user);
mysqli_stmt_execute($stmt);
$stmt_result = mysqli_stmt_get_result($stmt);

if (mysqli_num_rows($stmt_result) === 0) {
    $stmt = mysqli_prepare($conn, "INSERT INTO usaha (id_user, nama_usaha, kategori, jenis_usaha, lama_usaha, usia_pemilik, posisi, jenis_kelamin) 
              VALUES (?, ?, ?, '', 0, 0, '', '')");
    mysqli_stmt_bind_param($stmt, "iss", $id_user, $nama_usaha, $kategori);
    mysqli_stmt_execute($stmt);
    mysqli_stmt_close($stmt);
}

echo json_encode(["status" => "success", "message" => "Import data berhasil"]);
mysqli_close($conn);
?>
