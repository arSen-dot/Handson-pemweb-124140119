-- ============================================================
-- schema.sql — Pertemuan 12, Bagian 1
-- Basis data: krs_124140119 (Reksa Ariel Saputra, NIM 124140119)
-- Dijalankan dengan: psql -d krs_124140119 -f schema.sql
-- File ini re-runnable: DROP ... CASCADE di awal menghapus
-- tabel lama beserta dependensinya (krs) bila dijalankan ulang.
-- ============================================================

DROP TABLE IF EXISTS krs CASCADE;
DROP TABLE IF EXISTS mahasiswa CASCADE;
DROP TABLE IF EXISTS matkul CASCADE;

CREATE TABLE mahasiswa (
    id       SERIAL PRIMARY KEY,
    nim      VARCHAR(20) UNIQUE NOT NULL,
    nama     VARCHAR(100) NOT NULL,
    angkatan INT
);

CREATE TABLE matkul (
    id   SERIAL PRIMARY KEY,
    kode VARCHAR(12) UNIQUE NOT NULL,
    nama VARCHAR(100) NOT NULL,
    sks  INT CHECK (sks BETWEEN 1 AND 6)
);

CREATE TABLE krs (
    id           SERIAL PRIMARY KEY,
    mahasiswa_id INT REFERENCES mahasiswa(id) ON DELETE CASCADE,
    matkul_id    INT REFERENCES matkul(id) ON DELETE CASCADE,
    semester     INT NOT NULL,
    UNIQUE (mahasiswa_id, matkul_id, semester)
);
