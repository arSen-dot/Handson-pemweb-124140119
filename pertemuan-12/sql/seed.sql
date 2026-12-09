-- ============================================================
-- seed.sql — Pertemuan 12, Bagian 1
-- Data contoh: 3 mahasiswa, 5 mata kuliah, 6 baris KRS.
-- Dijalankan dengan: psql -d krs_124140119 -f seed.sql
-- ============================================================

INSERT INTO mahasiswa (nim, nama, angkatan) VALUES
    ('124140101', 'Budi Santoso', 2024),
    ('124140102', 'Ani Wijaya',   2024),
    ('124140103', 'Citra Lestari', 2024);

INSERT INTO matkul (kode, nama, sks) VALUES
    ('IF25-22014', 'Pengembangan Aplikasi Web', 3),
    ('IF25-22015', 'Basis Data',                 3),
    ('IF25-21008', 'Jaringan Komputer',          3),
    ('IF25-41029', 'Metode Penelitian',          2),
    ('IF25-22016', 'Sistem Informasi',           3);

-- KRS contoh: Budi mengambil 3 matkul di semester 3 (total 9 SKS),
-- Ani 2 matkul di semester 3 (6 SKS), Citra 1 matkul di semester 2.
INSERT INTO krs (mahasiswa_id, matkul_id, semester) VALUES
    (1, 1, 3),
    (1, 2, 3),
    (1, 3, 3),
    (2, 1, 3),
    (2, 2, 3),
    (3, 4, 2);
