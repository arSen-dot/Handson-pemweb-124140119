# Diagram ER — Pertemuan 12

Tempel blok Mermaid di bawah ini ke `NIM_TUGAS3_PEMWEB.pdf` (atau ke
README repo). Dibuat dengan Mermaid, bisa di-render di GitHub.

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

Catatan relasi:

- **mahasiswa — krs — matkul**: banyak-ke-banyak lewat tabel
  penghubung `krs`. Satu mahasiswa mengambil banyak matkul, satu
  matkul diambil banyak mahasiswa. `UNIQUE(mahasiswa_id, matkul_id,
  semester)` mencegah satu mahasiswa mengambil matkul yang sama
  dua kali di semester yang sama.
- **kategori — proyek**: satu-ke-banyak. Satu kategori (teknologi)
  dipakai banyak proyek; tiap proyek menunjuk satu `kategori_id`.
- **ON DELETE CASCADE**: menghapus mahasiswa menghapus baris KRS-nya;
  menghapus kategori menghapus proyek di kategori itu.
