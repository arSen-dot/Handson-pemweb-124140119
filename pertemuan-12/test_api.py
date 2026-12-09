# test_api.py — Pertemuan 12, Bagian 3 & 4
# Menguji logika API (CRUD, 404/409/422, kategori/proyek) lewat
# TestClient + dependency override.
#
# CATATAN: pengujian ini memakai SQLite in-memory, BUKAN PostgreSQL,
# supaya logika API bisa diuji tanpa server basis data. PostgreSQL
# sendiri diverifikasi terpisah di laptop (psql + uvicorn + /docs),
# lihat README bagian "Verifikasi di laptop".
#
# Jalankan: pytest -v

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from database import Base, get_db
from main import app

# Satu koneksi SQLite yang sama untuk semua session (StaticPool),
# supaya tabel in-memory tidak hilang antar request.
engine = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)

Base.metadata.create_all(bind=engine)


def override_get_db():
    with TestingSessionLocal() as db:
        yield db


app.dependency_overrides[get_db] = override_get_db

client = TestClient(app)

MATKUL_A = {"kode": "IF25-22014", "nama": "Pengembangan Aplikasi Web", "sks": 3}
MATKUL_B = {"kode": "IF25-22015", "nama": "Basis Data", "sks": 3}


# ------------------------------------------------------------------
# Matkul
# ------------------------------------------------------------------

def test_list_awal_kosong():
    r = client.get("/matkul")
    assert r.status_code == 200
    assert r.json() == []


def test_post_matkul_201():
    r = client.post("/matkul", json=MATKUL_A)
    assert r.status_code == 201
    body = r.json()
    assert body["kode"] == "IF25-22014"
    assert body["nama"] == "Pengembangan Aplikasi Web"
    assert body["sks"] == 3
    assert "id" in body


def test_post_duplikat_409():
    client.post("/matkul", json=MATKUL_B)
    r = client.post("/matkul", json=MATKUL_B)
    assert r.status_code == 409


def test_post_body_tidak_valid_422():
    # kode tidak cocok pola ^IF\d{2}-\d{5}$
    r = client.post("/matkul", json={"kode": "SALAH", "nama": "X", "sks": 3})
    assert r.status_code == 422
    # nama terlalu pendek
    r = client.post("/matkul", json={"kode": "IF25-22016", "nama": "AB", "sks": 3})
    assert r.status_code == 422
    # sks di luar 1-6
    r = client.post("/matkul", json={"kode": "IF25-22016", "nama": "Sistem Informasi", "sks": 9})
    assert r.status_code == 422


def test_list_dan_filter_sks():
    r = client.get("/matkul")
    assert r.status_code == 200
    assert len(r.json()) == 2
    r = client.get("/matkul", params={"sks": 3})
    assert len(r.json()) == 2
    r = client.get("/matkul", params={"sks": 2})
    assert r.json() == []
    r = client.get("/matkul", params={"batas": 1})
    assert len(r.json()) == 1


def test_detail_dan_404():
    r = client.get("/matkul/IF25-22014")
    assert r.status_code == 200
    assert r.json()["nama"] == "Pengembangan Aplikasi Web"
    r = client.get("/matkul/IF25-99999")
    assert r.status_code == 404


def test_put_dan_404():
    r = client.put(
        "/matkul/IF25-22015",
        json={"kode": "IF25-22015", "nama": "Basis Data Lanjut", "sks": 3},
    )
    assert r.status_code == 200
    assert r.json()["nama"] == "Basis Data Lanjut"
    r = client.put(
        "/matkul/IF25-99999",
        json={"kode": "IF25-99999", "nama": "Tidak Ada", "sks": 3},
    )
    assert r.status_code == 404


def test_delete_204_dan_404():
    r = client.delete("/matkul/IF25-22015")
    assert r.status_code == 204
    r = client.get("/matkul/IF25-22015")
    assert r.status_code == 404
    r = client.delete("/matkul/IF25-22015")
    assert r.status_code == 404


# ------------------------------------------------------------------
# Kategori + Proyek (Bagian 4)
# ------------------------------------------------------------------

def test_kategori_crud():
    r = client.post("/kategori", json={"nama": "Next.js"})
    assert r.status_code == 201
    kid = r.json()["id"]
    r = client.post("/kategori", json={"nama": "Next.js"})
    assert r.status_code == 409
    r = client.get("/kategori")
    assert r.status_code == 200
    assert any(k["nama"] == "Next.js" for k in r.json())
    r = client.put(f"/kategori/{kid}", json={"nama": "React"})
    assert r.status_code == 200
    assert r.json()["nama"] == "React"
    r = client.get("/kategori/9999")
    assert r.status_code == 404
    r = client.delete(f"/kategori/{kid}")
    assert r.status_code == 204
    r = client.delete(f"/kategori/{kid}")
    assert r.status_code == 404


def test_proyek_kategori_tidak_ada_404():
    r = client.post(
        "/proyek",
        json={
            "judul": "Proyek Hantu",
            "kategori_id": 9999,
            "tahun": 2025,
            "tautan": "https://example.com",
        },
    )
    assert r.status_code == 404


def test_proyek_flow_dengan_kategori_nama():
    r = client.post("/kategori", json={"nama": "Python"})
    assert r.status_code == 201
    kid = r.json()["id"]

    r = client.post(
        "/proyek",
        json={
            "judul": "Doeng Monitor",
            "kategori_id": kid,
            "tahun": 2025,
            "tautan": "https://monitor.arsene-cloud.my.id",
        },
    )
    assert r.status_code == 201
    pid = r.json()["id"]
    assert r.json()["kategori_nama"] == "Python"

    r = client.get("/proyek")
    assert r.status_code == 200
    assert any(
        p["judul"] == "Doeng Monitor" and p["kategori_nama"] == "Python"
        for p in r.json()
    )

    r = client.get(f"/proyek/{pid}")
    assert r.status_code == 200
    assert r.json()["kategori_nama"] == "Python"

    r = client.put(
        f"/proyek/{pid}",
        json={
            "judul": "Doeng Monitor v2",
            "kategori_id": kid,
            "tahun": 2026,
            "tautan": "https://monitor.arsene-cloud.my.id",
        },
    )
    assert r.status_code == 200
    assert r.json()["judul"] == "Doeng Monitor v2"

    r = client.put(
        f"/proyek/{pid}",
        json={
            "judul": "Gagal",
            "kategori_id": 9999,
            "tahun": 2026,
            "tautan": "https://example.com",
        },
    )
    assert r.status_code == 404

    r = client.get("/proyek/9999")
    assert r.status_code == 404

    r = client.delete(f"/proyek/{pid}")
    assert r.status_code == 204
    r = client.delete(f"/proyek/{pid}")
    assert r.status_code == 404
