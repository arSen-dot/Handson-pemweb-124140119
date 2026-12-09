"""API KRS — Tugas Praktikum Minggu 11 (Pertemuan 11)
Mata kuliah IF25-22014 Pengembangan Aplikasi Web, Teknik Informatika ITERA.
Nama : Reksa Ariel Saputra
NIM  : 124140119

Mengikuti "Kode gabungan: satu main.py untuk seluruh pertemuan"
(Materi FastAPI Pertemuan 11, hlm. 10-11), dengan penyesuaian:
- batas bawaan GET /matkul = 5 + A, A = digit terakhir NIM (9) -> 14
  (TODO Bagian 2: "batas bawaan 5 + A, A = digit terakhir NIM, 0 menjadi 5").
- Tambahan endpoint GET /matkul/cari (ditulis SEBELUM /matkul/{kode},
  karena FastAPI mencocokkan route sesuai urutan penulisan) dan
  GET /halo/{nama} (TODO Bagian 2).
- Data awal sama persis dengan starter dosen (4 matkul), hanya ditambah `id`
  1-4 karena MatkulOut butuh id. Data masih di list Python;
  PostgreSQL baru masuk Pertemuan 12.
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

app = FastAPI(title="API KRS")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Data awal (seed). "data" adalah list kerja yang diubah CRUD;
# "data_awal" dipakai test untuk mengembalikan keadaan semula.
data_awal = [
    {"id": 1, "kode": "IF25-22014", "nama": "Pengembangan Aplikasi Web", "sks": 3},
    {"id": 2, "kode": "IF25-22017", "nama": "Pengembangan Aplikasi Mobile", "sks": 3},
    {"id": 3, "kode": "IF25-21012", "nama": "Basis Data", "sks": 3},
    {"id": 4, "kode": "IF25-21099", "nama": "Kerja Praktik", "sks": 2},
]
data = [dict(m) for m in data_awal]


class MatkulIn(BaseModel):
    kode: str = Field(pattern=r"^IF\d{2}-\d{5}$")
    nama: str = Field(min_length=3)
    sks: int = Field(ge=1, le=6)


class MatkulOut(MatkulIn):
    id: int


@app.get("/")
def beranda():
    return {"pesan": "API KRS berjalan"}


@app.get("/matkul", response_model=list[MatkulOut])
def daftar(sks: int | None = None, batas: int = 14):
    hasil = [m for m in data if sks is None or m["sks"] == sks]
    return hasil[:batas]


# PENTING: path tetap ditulis SEBELUM path berparameter /matkul/{kode}.
# Kalau dibalik, "cari" ditangkap sebagai kode oleh endpoint detail -> 404.
@app.get("/matkul/cari", response_model=list[MatkulOut])
def cari(q: str = ""):
    kata = q.lower()
    return [m for m in data if kata in m["nama"].lower()]


@app.get("/matkul/{kode}", response_model=MatkulOut)
def detail(kode: str):
    for m in data:
        if m["kode"] == kode:
            return m
    raise HTTPException(404, "Matkul tidak ditemukan")


@app.get("/halo/{nama}")
def halo(nama: str):
    return {"pesan": f"Halo, {nama}!"}


@app.post("/matkul", response_model=MatkulOut, status_code=201)
def tambah(body: MatkulIn):
    if any(m["kode"] == body.kode for m in data):
        raise HTTPException(409, "Kode sudah ada")
    baru = {"id": max([m["id"] for m in data], default=0) + 1,
            **body.model_dump()}
    data.append(baru)
    return baru


@app.put("/matkul/{kode}", response_model=MatkulOut)
def ubah(kode: str, body: MatkulIn):
    for i, m in enumerate(data):
        if m["kode"] == kode:
            data[i] = {"id": m["id"], **body.model_dump()}
            return data[i]
    raise HTTPException(404, "Matkul tidak ditemukan")


@app.delete("/matkul/{kode}", status_code=204)
def hapus(kode: str):
    for i, m in enumerate(data):
        if m["kode"] == kode:
            del data[i]
            return
    raise HTTPException(404, "Matkul tidak ditemukan")
