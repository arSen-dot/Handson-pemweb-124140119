"""Test API KRS — Tugas Praktikum Minggu 11 (Pertemuan 11).

Jalankan dari folder ini:  pytest -v
Setiap test mendapat state data yang segar (fixture reset_data),
jadi urutan test tidak memengaruhi hasil.
"""

import copy

import pytest
from fastapi.testclient import TestClient

import main

client = TestClient(main.app)

MATKUL_BARU = {"kode": "IF25-22019", "nama": "Sistem Operasi", "sks": 3}


@pytest.fixture(autouse=True)
def reset_data():
    """Kembalikan list `data` ke keadaan awal sebelum setiap test."""
    main.data.clear()
    main.data.extend(copy.deepcopy(main.data_awal))
    yield
    main.data.clear()
    main.data.extend(copy.deepcopy(main.data_awal))


# --- Beranda & daftar -------------------------------------------------------

def test_beranda():
    r = client.get("/")
    assert r.status_code == 200
    assert r.json() == {"pesan": "API KRS berjalan"}


def test_daftar_default_batas():
    # batas bawaan = 5 + digit terakhir NIM (9) = 14; 4 matkul seed < 14,
    # jadi semua matkul kembali.
    r = client.get("/matkul")
    assert r.status_code == 200
    assert len(r.json()) == 4
    assert r.json()[0]["kode"] == "IF25-22014"


def test_daftar_batas_memotong():
    r = client.get("/matkul?batas=2")
    assert r.status_code == 200
    assert len(r.json()) == 2


def test_daftar_filter_sks():
    r = client.get("/matkul?sks=3")
    assert r.status_code == 200
    assert len(r.json()) == 3
    assert all(m["sks"] == 3 for m in r.json())
    r = client.get("/matkul?sks=2")
    assert r.status_code == 200
    assert len(r.json()) == 1
    assert r.json()[0]["kode"] == "IF25-21099"


def test_daftar_sks_bukan_angka_422():
    r = client.get("/matkul?sks=tiga")
    assert r.status_code == 422
    assert r.json()["detail"][0]["loc"] == ["query", "sks"]


# --- Detail & cari ----------------------------------------------------------

def test_detail_ditemukan():
    r = client.get("/matkul/IF25-22014")
    assert r.status_code == 200
    assert r.json()["nama"] == "Pengembangan Aplikasi Web"
    assert r.json()["sks"] == 3


def test_detail_tidak_ada_404():
    r = client.get("/matkul/IF25-99999")
    assert r.status_code == 404
    assert r.json()["detail"] == "Matkul tidak ditemukan"


def test_cari_mengembalikan_cocok():
    r = client.get("/matkul/cari?q=basis")
    assert r.status_code == 200
    assert len(r.json()) == 1
    assert r.json()[0]["kode"] == "IF25-21012"


def test_cari_tidak_ditelan_route_detail():
    # Kalau /matkul/cari ditulis sesudah /matkul/{kode}, "cari" ditangkap
    # sebagai kode dan berakhir 404. Test ini membuktikan urutannya benar.
    r = client.get("/matkul/cari?q=web")
    assert r.status_code == 200
    assert any(m["kode"] == "IF25-22014" for m in r.json())


def test_cari_case_insensitive():
    r = client.get("/matkul/cari?q=MOBILE")
    assert r.status_code == 200
    assert len(r.json()) == 1


def test_cari_tanpa_cocok():
    r = client.get("/matkul/cari?q=astronomi")
    assert r.status_code == 200
    assert r.json() == []


def test_halo():
    r = client.get("/halo/Reksa")
    assert r.status_code == 200
    assert r.json() == {"pesan": "Halo, Reksa!"}


# --- POST -------------------------------------------------------------------

def test_post_berhasil_201():
    r = client.post("/matkul", json=MATKUL_BARU)
    assert r.status_code == 201
    assert r.json()["id"] == 5
    assert r.json()["kode"] == "IF25-22019"
    assert len(client.get("/matkul").json()) == 5


def test_post_duplikat_409():
    r = client.post("/matkul", json={
        "kode": "IF25-22014", "nama": "Duplikat", "sks": 3})
    assert r.status_code == 409
    assert r.json()["detail"] == "Kode sudah ada"


@pytest.mark.parametrize("body", [
    # 1. Tidak punya nama.
    {"kode": "IF25-22019", "sks": 3},
    # 2. Kode tidak mengikuti pola IF + 2 angka + "-" + 5 angka.
    {"kode": "XX-123", "nama": "Sistem Operasi", "sks": 3},
    # 3. SKS ditulis sebagai teks.
    {"kode": "IF25-22019", "nama": "Sistem Operasi", "sks": "tiga"},
    # 4. SKS 9, padahal paling banyak 6.
    {"kode": "IF25-22019", "nama": "Sistem Operasi", "sks": 9},
])
def test_post_body_salah_422(body):
    r = client.post("/matkul", json=body)
    assert r.status_code == 422
    assert "detail" in r.json()
    # Validasi gagal sebelum fungsi berjalan: list tidak berubah.
    assert len(client.get("/matkul").json()) == 4


# --- PUT & DELETE -----------------------------------------------------------

def test_put_berhasil():
    r = client.put("/matkul/IF25-21012", json={
        "kode": "IF25-21012", "nama": "Basis Data Lanjut", "sks": 4})
    assert r.status_code == 200
    assert r.json()["nama"] == "Basis Data Lanjut"
    assert r.json()["sks"] == 4
    assert r.json()["id"] == 3  # id lama dipertahankan


def test_put_tidak_ada_404():
    r = client.put("/matkul/IF25-99999", json={
        "kode": "IF25-99999", "nama": "Tidak Ada", "sks": 3})
    assert r.status_code == 404
    assert r.json()["detail"] == "Matkul tidak ditemukan"


def test_delete_204_lalu_404():
    r = client.delete("/matkul/IF25-21012")
    assert r.status_code == 204
    assert r.content == b""  # 204: tidak ada body
    assert len(client.get("/matkul").json()) == 3
    # Hapus kedua kali: sudah tidak ada.
    r = client.delete("/matkul/IF25-21012")
    assert r.status_code == 404


def test_delete_tidak_ada_404():
    r = client.delete("/matkul/IF25-99999")
    assert r.status_code == 404


# --- CORS -------------------------------------------------------------------

def test_cors_header_untuk_localhost_3000():
    r = client.get("/matkul", headers={"Origin": "http://localhost:3000"})
    assert r.status_code == 200
    assert r.headers["access-control-allow-origin"] == "http://localhost:3000"


def test_cors_preflight():
    r = client.options(
        "/matkul",
        headers={
            "Origin": "http://localhost:3000",
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "content-type",
        },
    )
    assert r.status_code == 200
    assert r.headers["access-control-allow-origin"] == "http://localhost:3000"
