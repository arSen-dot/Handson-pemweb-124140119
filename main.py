from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI(title="API KRS")

DATA: list[dict] = [
    {"kode": "IF25-22014", "nama": "Pengembangan Aplikasi Web", "sks": 3},
    {"kode": "IF25-22017", "nama": "Pengembangan Aplikasi Mobile", "sks": 3},
    {"kode": "IF25-21012", "nama": "Basis Data", "sks": 3},
    {"kode": "IF25-21099", "nama": "Kerja Praktik", "sks": 2},
]

@app.get("/")
def beranda():
    return {"pesan": "API KRS berjalan"}

# Bagian 2.1 (TODO 1): GET /matkul dengan query sks (opsional) dan batas.
# Batas bawaan = 5 + A, A = digit terakhir NIM (9) -> 14.
@app.get("/matkul")
def daftar(sks: int | None = None, batas: int = 14):
    hasil = [m for m in DATA if sks is None or m["sks"] == sks]
    return hasil[:batas]

# Bagian 2.2 (TODO 2): GET /matkul/{kode}, 404 bila kode tidak ada.
@app.get("/matkul/{kode}")
def detail(kode: str):
    for m in DATA:
        if m["kode"] == kode:
            return m
    raise HTTPException(404, "Matkul tidak ditemukan")

# TODO 3: model MatkulIn dan POST /matkul (201, 409 bila kode sudah ada)
# TODO 4: PUT /matkul/{kode} dan DELETE /matkul/{kode} (204)
# TODO tingkat 3: CORSMiddleware untuk http://localhost:3000
