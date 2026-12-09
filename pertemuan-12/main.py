# main.py — Pertemuan 12, Bagian 3 & 4
# API KRS + Portofolio Proyek di atas PostgreSQL (SQLAlchemy).
# Kontrak API identik dengan Pertemuan 11 — yang berubah hanya
# sumber datanya: dari list Python menjadi PostgreSQL.
#
# Jalankan: uvicorn main:app --reload
# Dokumentasi interaktif: http://localhost:8000/docs

from typing import Annotated, Optional

from fastapi import Depends, FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from database import get_db
from models import Kategori, Matkul, Proyek

app = FastAPI(title="API KRS + Portofolio Proyek")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)

DB = Annotated[Session, Depends(get_db)]


# ------------------------------------------------------------------
# Bagian 3 — Matkul
# ------------------------------------------------------------------

class MatkulIn(BaseModel):
    kode: str = Field(pattern=r"^IF\d{2}-\d{5}$")
    nama: str = Field(min_length=3)
    sks: int = Field(ge=1, le=6)
    deskripsi: Optional[str] = None


class MatkulOut(MatkulIn):
    id: int
    model_config = {"from_attributes": True}


@app.get("/matkul", response_model=list[MatkulOut])
def daftar_matkul(
    db: DB,
    sks: Optional[int] = Query(default=None, ge=1, le=6),
    batas: int = Query(default=10, ge=1, le=100),
):
    stmt = select(Matkul).order_by(Matkul.nama)
    if sks is not None:
        stmt = stmt.where(Matkul.sks == sks)
    return db.scalars(stmt.limit(batas)).all()


@app.get("/matkul/{kode}", response_model=MatkulOut)
def detail_matkul(kode: str, db: DB):
    m = db.scalar(select(Matkul).where(Matkul.kode == kode))
    if m is None:
        raise HTTPException(404, "Matkul tidak ditemukan")
    return m


@app.post("/matkul", response_model=MatkulOut, status_code=201)
def tambah_matkul(body: MatkulIn, db: DB):
    baru = Matkul(**body.model_dump())
    db.add(baru)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "Kode sudah ada")
    db.refresh(baru)
    return baru


@app.put("/matkul/{kode}", response_model=MatkulOut)
def ubah_matkul(kode: str, body: MatkulIn, db: DB):
    m = db.scalar(select(Matkul).where(Matkul.kode == kode))
    if m is None:
        raise HTTPException(404, "Matkul tidak ditemukan")
    m.kode = body.kode
    m.nama = body.nama
    m.sks = body.sks
    m.deskripsi = body.deskripsi
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "Kode sudah ada")
    db.refresh(m)
    return m


@app.delete("/matkul/{kode}", status_code=204)
def hapus_matkul(kode: str, db: DB):
    m = db.scalar(select(Matkul).where(Matkul.kode == kode))
    if m is None:
        raise HTTPException(404, "Matkul tidak ditemukan")
    db.delete(m)
    db.commit()
    return None


# ------------------------------------------------------------------
# Bagian 4 — Kategori (teknologi proyek)
# ------------------------------------------------------------------

class KategoriIn(BaseModel):
    nama: str = Field(min_length=2)


class KategoriOut(KategoriIn):
    id: int
    model_config = {"from_attributes": True}


@app.get("/kategori", response_model=list[KategoriOut])
def daftar_kategori(db: DB):
    return db.scalars(select(Kategori).order_by(Kategori.nama)).all()


@app.get("/kategori/{kategori_id}", response_model=KategoriOut)
def detail_kategori(kategori_id: int, db: DB):
    k = db.get(Kategori, kategori_id)
    if k is None:
        raise HTTPException(404, "Kategori tidak ditemukan")
    return k


@app.post("/kategori", response_model=KategoriOut, status_code=201)
def tambah_kategori(body: KategoriIn, db: DB):
    baru = Kategori(**body.model_dump())
    db.add(baru)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "Nama kategori sudah ada")
    db.refresh(baru)
    return baru


@app.put("/kategori/{kategori_id}", response_model=KategoriOut)
def ubah_kategori(kategori_id: int, body: KategoriIn, db: DB):
    k = db.get(Kategori, kategori_id)
    if k is None:
        raise HTTPException(404, "Kategori tidak ditemukan")
    k.nama = body.nama
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "Nama kategori sudah ada")
    db.refresh(k)
    return k


@app.delete("/kategori/{kategori_id}", status_code=204)
def hapus_kategori(kategori_id: int, db: DB):
    k = db.get(Kategori, kategori_id)
    if k is None:
        raise HTTPException(404, "Kategori tidak ditemukan")
    db.delete(k)
    db.commit()
    return None


# ------------------------------------------------------------------
# Bagian 4 — Proyek (item koleksi Portofolio Proyek)
# ------------------------------------------------------------------

class ProyekIn(BaseModel):
    judul: str = Field(min_length=3)
    kategori_id: int
    tahun: int = Field(ge=2000, le=2100)
    tautan: str = Field(min_length=1)


class ProyekOut(BaseModel):
    id: int
    judul: str
    kategori_id: int
    kategori_nama: Optional[str] = None
    tahun: int
    tautan: str
    model_config = {"from_attributes": True}


def _proyek_out(p: Proyek) -> ProyekOut:
    return ProyekOut(
        id=p.id,
        judul=p.judul,
        kategori_id=p.kategori_id,
        kategori_nama=p.kategori.nama if p.kategori is not None else None,
        tahun=p.tahun,
        tautan=p.tautan,
    )


@app.get("/proyek", response_model=list[ProyekOut])
def daftar_proyek(db: DB, kategori_id: Optional[int] = None):
    stmt = select(Proyek).order_by(Proyek.tahun.desc(), Proyek.judul)
    if kategori_id is not None:
        stmt = stmt.where(Proyek.kategori_id == kategori_id)
    return [_proyek_out(p) for p in db.scalars(stmt).all()]


@app.get("/proyek/{proyek_id}", response_model=ProyekOut)
def detail_proyek(proyek_id: int, db: DB):
    p = db.get(Proyek, proyek_id)
    if p is None:
        raise HTTPException(404, "Proyek tidak ditemukan")
    return _proyek_out(p)


@app.post("/proyek", response_model=ProyekOut, status_code=201)
def tambah_proyek(body: ProyekIn, db: DB):
    k = db.get(Kategori, body.kategori_id)
    if k is None:
        raise HTTPException(404, "Kategori tidak ditemukan")
    baru = Proyek(**body.model_dump())
    db.add(baru)
    db.commit()
    db.refresh(baru)
    return _proyek_out(baru)


@app.put("/proyek/{proyek_id}", response_model=ProyekOut)
def ubah_proyek(proyek_id: int, body: ProyekIn, db: DB):
    p = db.get(Proyek, proyek_id)
    if p is None:
        raise HTTPException(404, "Proyek tidak ditemukan")
    k = db.get(Kategori, body.kategori_id)
    if k is None:
        raise HTTPException(404, "Kategori tidak ditemukan")
    p.judul = body.judul
    p.kategori_id = body.kategori_id
    p.tahun = body.tahun
    p.tautan = body.tautan
    db.commit()
    db.refresh(p)
    return _proyek_out(p)


@app.delete("/proyek/{proyek_id}", status_code=204)
def hapus_proyek(proyek_id: int, db: DB):
    p = db.get(Proyek, proyek_id)
    if p is None:
        raise HTTPException(404, "Proyek tidak ditemukan")
    db.delete(p)
    db.commit()
    return None
