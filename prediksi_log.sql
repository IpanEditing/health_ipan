-- ============================================================
-- Tabel riwayat prediksi (Webhook + Schedule)
-- Import lewat phpMyAdmin: database if0_43374478_health_db
-- ============================================================

CREATE TABLE IF NOT EXISTS `prediksi_log` (
  `log_id` int(11) NOT NULL AUTO_INCREMENT,
  `id_umkm` varchar(100) NOT NULL,
  `total_skor` decimal(5,2) NOT NULL DEFAULT 0,
  `status` varchar(40) NOT NULL DEFAULT '',
  `sumber` varchar(20) NOT NULL DEFAULT 'webhook',
  `dibuat_pada` datetime NOT NULL,
  PRIMARY KEY (`log_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
