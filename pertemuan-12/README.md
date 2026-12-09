# PAW — Tugas Praktikum Minggu 12: PostgreSQL + SQLAlchemy + Alembic + FastAPI

**Reksa Ariel Saputra — NIM 124140119 — IF25-22014 Pengembangan Aplikasi Web, Pertemuan 12**
Batas kumpul: 10 Desember 2026, 00.00. Sumber materi: Sesi 62 "Basis Data PostgreSQL"
(portal Kuliah Pak Habib). Kalimat kunci: *Browser menampilkan, Server memeriksa,
PostgreSQL menyimpan.*

Di Pertemuan 11, API mata kuliah sudah lengkap tapi datanya tinggal di list Python di
memori server — sekali server dimuat ulang, data tambahan hilang. Pertemuan ini
mengganti tempat simpan itu dengan PostgreSQL, tanpa mengubah kontrak API-nya.

---

## Isi folder

| Berkas | Isi |
| --- | --- |
| `sql/schema.sql` | Tabel `mahasiswa`, `matkul`, `krs` (Bagian 1) |
| `sql/seed.sql` | 3 mahasiswa, 5 matkul, 6 baris KRS |
| `sql/query.sql` | 4 query Bagian 1 (INSERT diriku, KRS semester 3, JOIN, HAVING) |
| `database.py` | Engine + `SessionLocal` + `get_db()` (SQLAlchemy 2.0) |
| `models.py` | Model `Matkul`, `Kategori`, `Proyek` |
| `coba.py` | Script baca/tulis Bagian 2 (+ eksperimen `--no-commit`) |
| `alembic.ini`, `alembic/` | Konfigurasi + 3 migrasi (`0001` → `0002` → `0003`) |
| `main.py` | FastAPI: `/matkul`, `/kategori`, `/proyek` |
| `seed_bagian4.py` | Seed 5 kategori + 5 proyek portofolio |
| `test_api.py` | 11 test pytest (SQLite in-memory, lihat catatan di bawah) |
| `diagram-erd.md` | Diagram ER (Mermaid) — sama dengan yang di bawah |
| `requirements.txt` | Dependensi |
| `.env.example` | Contoh `DATABASE_URL` (salin ke `.env`, sesuaikan bila perlu) |
| `.gitignore` | `.env`, `__pycache__/`, `.venv/` |

---

## Diagram ER

```mermaid
erDiagram
    mahasiswa ||--o{ krs : "mengambil"
    matkul ||--o{ krs : "diambil oleh"
    kategori ||--o{ proyek : "memiliki"

    mahasiswa {
        int id PK
        string nim "UNIQUE, NOT NULL"
        string nama
        int angkatan
    }

    matkul {
        int id PK
        string kode "UNIQUE, NOT NULL"
        string nama
        int sks "CHECK 1-6"
        string deskripsi "nullable"
    }

    krs {
        int id PK
        int mahasiswa_id FK "ON DELETE CASCADE"
        int matkul_id FK "ON DELETE CASCADE"
        int semester
    }

    kategori {
        int id PK
        string nama "UNIQUE"
    }

    proyek {
        int id PK
        string judul
        int kategori_id FK "ON DELETE CASCADE"
        int tahun
        string tautan
    }
```

Relasi: `mahasiswa`—`krs`—`matkul` banyak-ke-banyak lewat tabel penghubung `krs`;
`kategori`—`proyek` satu-ke-banyak. `ON DELETE CASCADE`: hapus mahasiswa → baris
KRS-nya ikut terhapus; hapus kategori → proyeknya ikut terhapus.

---

## Langkah 0 — Persiapan (sekali saja)

PostgreSQL 19 sudah terpasang di laptop. Buat virtual environment dan install
dependensi dari folder ini:

```bash
python -m venv .venv
.venv\Scripts\activate        # Windows (PowerShell/CMD)
pip install -r requirements.txt
copy .env.example .env        # sesuaikan user/password bila berbeda
```

> `.env` berisi password basis data — **jangan pernah di-commit** (sudah ada di
> `.gitignore`).

---

## Bagian 1 — SQL di psql

```bash
psql -U postgres -c "CREATE DATABASE krs_124140119;"
psql -U postgres -d krs_124140119 -f sql/schema.sql
psql -U postgres -d krs_124140119 -f sql/seed.sql
psql -U postgres -d krs_124140119 -f sql/query.sql
```

Apa yang dibuktikan tiap query di `sql/query.sql`:

- **(a) INSERT diriku** — `Reksa Ariel Saputra` (nim `124140119`, angkatan 2024)
  masuk ke `mahasiswa`. `ON CONFLICT DO NOTHING` membuat file re-runnable:
  dijalankan dua kali pun tidak error dan tidak menduplikasi.
- **(b) INSERT 3 KRS semester 3** — aku mengambil Pengembangan Aplikasi Web,
  Basis Data, dan Jaringan Komputer di semester 3 (total 9 SKS).
- **(c) KRS lengkap semester 3** — `JOIN` tiga tabel (`krs` + `mahasiswa` +
  `matkul`), disaring `semester = 3` dan `nim = '124140119'`. Harusnya muncul
  3 baris: nama mahasiswa, kode, nama matkul, SKS.
- **(d) Total SKS per mahasiswa > 6** — `GROUP BY` + `HAVING SUM(sks) > 6`.
  Yang muncul: Budi Santoso (9 SKS) dan aku (9 SKS). Ani (6 SKS) dan Citra
  (2 SKS) tidak muncul, karena syaratnya **di atas** 6. `HAVING` dipakai karena
  syaratnya atas hasil penjumlahan (sesudah pengelompokan); `WHERE` menyaring
  sebelum pengelompokan dan tidak bisa dipakai untuk `SUM()`.

Periksa tabel dengan `\dt` dan struktur dengan `\d matkul` di psql.

---

## Bagian 2 — SQLAlchemy dan `coba.py`

```bash
python coba.py
python coba.py        # jalankan kedua kalinya — baca penjelasannya
python coba.py --no-commit
```

**Kenapa run kedua datanya tetap ada?** Dua alasan, keduanya penting:

1. `db.commit()` di run pertama sudah menulis baris `IF25-22017 Kecerdasan
   Buatan` **permanen** ke PostgreSQL — data hidup di basis data, bukan di
   memori proses.
2. Kolom `kode` di tabel `matkul` bersifat `UNIQUE`, jadi INSERT yang sama di
   run kedua ditolak PostgreSQL (`IntegrityError`). Script menangkap error
   itu, melakukan `rollback`, dan melapor — tanpa menghapus atau menduplikasi
   data lama. Data dari run pertama tetap utuh.

**Kenapa `--no-commit` tidak menyimpan apa-apa?** Session adalah satu
transaksi. Tanpa `commit`, saat session ditutup transaksi di-rollback
diam-diam: INSERT dibatalkan, tanpa error, tanpa jejak. Matkul `IF25-22018
Pemrograman Mobile` tidak akan terlihat di psql maupun di run berikutnya.
Inilah jebakan klasik "POST balas 201 tapi data tidak ada di psql" — penyebab
paling mungkin: `db.commit()` terlupa.

---

## Bagian 3 — Alembic + FastAPI

> **PENTING — urutan migrasi vs skema Bagian 1.** Tabel `matkul` SUDAH dibuat
> oleh `schema.sql` di Bagian 1. Kalau langsung `alembic upgrade head`,
> migrasi `0001` (buat tabel `matkul`) akan gagal: *relation "matkul" already
> exists*. Karena itu beri tahu Alembic bahwa `0001` sudah tercapai, baru
> upgrade sisanya:

```bash
alembic stamp 0001          # catat 0001 sebagai sudah diterapkan (tabelnya sudah ada dari schema.sql)
alembic upgrade head        # jalankan 0002 (tambah kolom deskripsi) + 0003 (tabel kategori + proyek)
alembic current             # harus menunjukkan 0003 (head)
uvicorn main:app --reload
```

- Rantai migrasinya: `0001` buat tabel `matkul` (tanpa `deskripsi`) →
  `0002` tambah kolom `deskripsi` → `0003` buat tabel `kategori` + `proyek`.
  Pada basis data segar (tanpa `schema.sql`) `alembic upgrade head` saja
  cukup; pada basis data yang sudah berisi Bagian 1, pakai `stamp` di atas.
  Cek riwayat dengan `alembic history`.
- Buka **http://localhost:8000/docs** dan coba:
  - `GET /matkul` (coba filter `?sks=3` dan `?batas=2`)
  - `GET /matkul/IF25-22014`
  - `POST /matkul` dengan body `{"kode": "IF25-22017", "nama": "Kecerdasan Buatan", "sks": 3}` — coba kirim dua kali: yang kedua dibalas **409** (kode sudah ada)
  - `POST /matkul` dengan kode salah pola atau `sks: 9` — dibalas **422**
  - `PUT /matkul/{kode}` dan `DELETE /matkul/{kode}` — kode yang tidak ada dibalas **404**
- **Bukti data bertahan:** tambah satu matkul lewat `/docs`, lalu matikan
  server (`Ctrl+C`), nyalakan lagi (`uvicorn main:app --reload`), lalu
  `GET /matkul` — matkul tadi masih ada. Di Pertemuan 11, data itu hilang
  karena tinggal di list memori; sekarang ia tinggal di PostgreSQL.

> Pengingat dari materi: `alembic revision --autogenerate` menulis migrasi
> dari selisih model vs basis data — **baca dulu berkasnya sebelum upgrade**.
> Ganti nama kolom terlihat sebagai drop + add, dan isi kolom lama hilang.

---

## Bagian 4 — Portofolio Proyek (tema UTS)

Tema UTS-ku: **PORTOFOLIO PROYEK** — koleksi proyekku sendiri. Dulu item
koleksi disimpan di local storage; sekarang pindah ke PostgreSQL lewat API,
dengan pola yang sama seperti Bagian 3.

```bash
alembic upgrade head        # kalau belum (migrasi 0003 membuat tabelnya)
python seed_bagian4.py      # isi 5 kategori + 5 proyek
uvicorn main:app --reload
```

Kategori (teknologi): React, Next.js, Python, Astro, TypeScript.
Proyek: Quest Academy (React, 2024), Tabungan Bersama (Next.js, 2024),
Website SDN 3 Way Galih (Astro, 2025), Doeng Monitor (Python, 2025),
Portfolio Pribadi (TypeScript, 2025).

Endpoint Bagian 4: `GET/POST/PUT/DELETE /kategori` dan `/proyek`.
`GET /proyek` mengembalikan tiap proyek beserta `kategori_nama` (nama
teknologinya, bukan cuma id). `POST /proyek` dengan `kategori_id` yang tidak
ada dibalas **404**.

**Catatan tautan:** hanya tautan Tabungan Bersama yang pasti
(`https://saving-with-friends.vercel.app/`). Tautan proyek lain memakai
halaman proyek yang kuketahui (`sdn3-waygalih.pages.dev`,
`monitor.arsene-cloud.my.id`, `arsene-cloud.my.id`) atau profil GitHub
(`https://github.com/arSen-dot`) untuk Quest Academy — ganti dengan URL
aslinya bila sudah ada sebelum PDF dikumpulkan.

Langkah React (di repo UTS, bukan di folder ini): ganti local storage dengan
`fetch` ke `GET /proyek` saat halaman dibuka, tambah lewat `POST`, tampilkan
keadaan memuat dan gagal, dan izinkan alamat website di CORS FastAPI
(saat ini diizinkan: `http://localhost:3000`).

---

## Pengujian (pytest)

```bash
pytest -v
```

Test memakai **SQLite in-memory** lewat dependency override (`get_db`
diganti session SQLite), supaya logika API bisa diuji tanpa server basis
data. Yang diuji: list + filter, detail 404, POST 201, duplikat 409, body
tidak valid 422, PUT 404, DELETE 204, CRUD kategori, proyek dengan
`kategori_id` tidak ada → 404, dan `kategori_nama` di respons proyek.
**PostgreSQL sendiri diverifikasi terpisah** dengan langkah psql + uvicorn +
`/docs` di atas — test SQLite membuktikan logika API, bukan perilaku
PostgreSQL.

Hasil di mesin pengembang: **11 test, semuanya lolos.**

---

## Yang masuk ke `NIM_TUGAS3_PEMWEB.pdf`

1. Tautan repo (tautan commit, bukan hanya tautan repo) + penjelasan singkat
   perubahan per bagian.
2. Diagram tabel — pakai `diagram-erd.md` (blok Mermaid di atas).
3. Tangkapan layar `/docs`: `GET /matkul`, `POST /matkul` (201 lalu 409),
   `GET /proyek` (dengan `kategori_nama`).
4. Bukti data tetap ada setelah server dimuat ulang: screenshot `GET /matkul`
   sebelum dan sesudah restart.
5. Penjelasan Bagian 2 dengan kalimat sendiri: kenapa run kedua `coba.py`
   datanya tetap ada, dan apa yang terjadi tanpa `commit`.

> Screenshot dan PDF dibuat sendiri di laptop (langkah milik mahasiswa).
> Folder ini berisi kode + panduan lengkap untuk melakukannya.
