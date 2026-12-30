<?php
header("Content-Type: application/json; charset=UTF-8");
header("Access-Control-Allow-Origin: https://health9.site.je");

/** @var mysqli $conn */
include 'config.php';

// Ambil data JSON dari React
$data = json_decode(file_get_contents("php://input"), true);

if ($data && isset($data['user_id']) && isset($data['answers'])) {
    $user_id = intval($data['user_id']);
    $answers = $data['answers'];

    if (!empty($answers)) {
        $total_skor = 0;
        $jumlah_pertanyaan = count($answers);

        // Hitung total dari semua jawaban
        foreach ($answers as $nilai) {
            $total_skor += intval($nilai);
        }

        // Rumus Average (Rata-rata)
        $rerata = $total_skor / $jumlah_pertanyaan;

        // Simpan ke database menggunakan prepared statement
        $stmt = mysqli_prepare(
            $conn,
            "INSERT INTO assessment (user_id, skor_values, tanggal) VALUES (?, ?, NOW())"
        );
        mysqli_stmt_bind_param($stmt, "id", $user_id, $rerata);

        if (mysqli_stmt_execute($stmt)) {
            echo json_encode([
                "status" => "success",
                "message" => "Skor rata-rata berhasil disimpan",
                "average_score" => round($rerata, 2)
            ]);
        } else {
            echo json_encode(["status" => "error", "message" => mysqli_stmt_error($stmt)]);
        }
        
        mysqli_stmt_close($stmt);
    } else {
        echo json_encode(["status" => "error", "message" => "Data jawaban kosong"]);
    }
} else {
    echo json_encode(["status" => "error", "message" => "Data tidak lengkap"]);
}
?>
