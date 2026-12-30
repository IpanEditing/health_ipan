-- ============================================================
-- JOBSHEET 6 — SQL: SELECT, WHERE, CASE, JOIN, GROUP BY, HAVING
-- Database: if0_43374478_health_db
-- Tabel: users, usaha, asesmen, prediksi_log
-- ============================================================

-- ------------------------------------------------------------
-- T1. SELECT + WHERE + ORDER BY + LIMIT
--     Ambil 10 asesmen terbaik.
-- ------------------------------------------------------------
SELECT
    id_asesmen,
    id_user,
    total_score,
    status,
    tanggal_asesmen
FROM asesmen
WHERE total_score >= 70
ORDER BY total_score DESC
LIMIT 10;

-- ------------------------------------------------------------
-- T2. CASE — ubah angka jadi label status prediksi.
-- ------------------------------------------------------------
SELECT
    log_id,
    id_umkm,
    total_skor,
    CASE
        WHEN total_skor >= 25 THEN 'SANGAT_SEHAT'
        WHEN total_skor >= 19 THEN 'SEHAT'
        WHEN total_skor >= 13 THEN 'CUKUP_SEHAT'
        ELSE 'KURANG_SEHAT'
    END AS kategori_status,
    sumber,
    dibuat_pada
FROM prediksi_log
ORDER BY log_id DESC
LIMIT 20;

-- ------------------------------------------------------------
-- T3. INNER JOIN tiga tabel — gabungkan asesmen, usaha, users.
-- ------------------------------------------------------------
SELECT
    us.nama_usaha,
    usr.username,
    us.kategori,
    a.total_score,
    a.status
FROM asesmen a
INNER JOIN usaha us ON a.id_user = us.id_user
INNER JOIN users usr ON usr.id_user = us.id_user
ORDER BY a.total_score DESC
LIMIT 10;

-- ------------------------------------------------------------
-- T4. LEFT JOIN — tetap tampilkan UMKM yang belum punya asesmen.
--     COUNT(a.id_asesmen) = 0 berarti belum ada asesmen.
-- ------------------------------------------------------------
SELECT
    us.nama_usaha,
    us.kategori,
    COUNT(a.id_asesmen) AS jumlah_asesmen
FROM usaha us
LEFT JOIN asesmen a ON a.id_user = us.id_user
GROUP BY us.nama_usaha, us.kategori
HAVING COUNT(a.id_asesmen) = 0
ORDER BY us.nama_usaha;

-- ------------------------------------------------------------
-- T5. GROUP BY + COUNT + AVG + MIN + MAX + HAVING
--     Ringkasan skor per kategori usaha.
-- ------------------------------------------------------------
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
ORDER BY rata_skor DESC;

-- ------------------------------------------------------------
-- T6. GROUP BY pada tabel prediksi_log — ringkasan per sumber.
-- ------------------------------------------------------------
SELECT
    sumber,
    COUNT(*) AS jumlah_prediksi,
    ROUND(AVG(total_skor), 2) AS rata_skor
FROM prediksi_log
GROUP BY sumber
ORDER BY jumlah_prediksi DESC;
