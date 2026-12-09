-- ============================================================
-- query.sql — Pertemuan 12, Bagian 1
-- Dijalankan dengan: psql -d krs_124140119 -f query.sql
-- Semua query memakai data hasil schema.sql + seed.sql.
-- ============================================================

-- (a) Tambahkan diriku ke tabel mahasiswa.
--     ON CONFLICT DO NOTHING: kalau dijalankan dua kali,
--     baris yang sama (nim unik) tidak ditambahkan lagi dan
--     perintah tidak error — file tetap re-runnable.
INSERT INTO mahasiswa (nim, nama, angkatan)
VALUES ('124140119', 'Reksa Ariel Saputra', 2024)
ON CONFLICT (nim) DO NOTHING;

-- (b) Ambil 3 mata kuliah untukku di semester 3.
--     id mahasiswa Reksa = 4 (setelah 3 mahasiswa seed),
--     matkul: 1 = Pengembangan Aplikasi Web,
--             2 = Basis Data,
--             3 = Jaringan Komputer.
--     Subquery di bawah mencari id berdasarkan nim/kode,
--     jadi tetap benar walau urutan id berbeda.
INSERT INTO krs (mahasiswa_id, matkul_id, semester)
SELECT m.id, mk.id, 3
FROM mahasiswa m
CROSS JOIN matkul mk
WHERE m.nim = '124140119'
  AND mk.kode IN ('IF25-22014', 'IF25-22015', 'IF25-21008')
ON CONFLICT (mahasiswa_id, matkul_id, semester) DO NOTHING;

-- (c) KRS lengkap semester 3 milikku: JOIN tiga tabel.
--     Menampilkan nama mahasiswa, kode + nama mata kuliah, dan SKS.
SELECT m.nama AS nama_mahasiswa,
       mk.kode,
       mk.nama AS nama_matkul,
       mk.sks
FROM krs
JOIN mahasiswa m  ON m.id  = krs.mahasiswa_id
JOIN matkul mk    ON mk.id = krs.matkul_id
WHERE krs.semester = 3
  AND m.nim = '124140119'
ORDER BY mk.nama;

-- (d) Total SKS per mahasiswa, hanya yang di atas 6 SKS.
--     WHERE menyaring sebelum pengelompokan, HAVING menyaring
--     SESUDAH pengelompokan — jadi syarat atas SUM() harus HAVING.
SELECT m.nama AS nama_mahasiswa,
       SUM(mk.sks) AS total_sks
FROM krs
JOIN mahasiswa m  ON m.id  = krs.mahasiswa_id
JOIN matkul mk    ON mk.id = krs.matkul_id
GROUP BY m.nama
HAVING SUM(mk.sks) > 6
ORDER BY total_sks DESC;
