# seed_bagian4.py — Pertemuan 12, Bagian 4
# Mengisi kategori (teknologi) + 5 proyek portofolio Reksa.
#
# Jalankan SETELAH `alembic upgrade head`:
#     python seed_bagian4.py
#
# Tautan: hanya Tabungan Bersama yang tautannya pasti
# (https://saving-with-friends.vercel.app/). Tautan proyek lain
# memakai repo GitHub arSen-dot sebagai placeholder — ganti
# dengan URL aslinya bila sudah ada (lihat README).

from sqlalchemy.orm import Session

from database import SessionLocal
from models import Kategori, Proyek

KATEGORI = ["React", "Next.js", "Python", "Astro", "TypeScript"]

# (judul, kategori, tahun, tautan)
PROYEK = [
    (
        "Quest Academy",
        "React",
        2024,
        "https://github.com/arSen-dot",
    ),
    (
        "Tabungan Bersama",
        "Next.js",
        2024,
        "https://saving-with-friends.vercel.app/",
    ),
    (
        "Website SDN 3 Way Galih",
        "Astro",
        2025,
        "https://sdn3-waygalih.pages.dev",
    ),
    (
        "Doeng Monitor",
        "Python",
        2025,
        "https://monitor.arsene-cloud.my.id",
    ),
    (
        "Portfolio Pribadi",
        "TypeScript",
        2025,
        "https://arsene-cloud.my.id",
    ),
]


def main() -> None:
    with SessionLocal() as db:
        kategori_by_nama: dict[str, Kategori] = {}
        for nama in KATEGORI:
            k = db.query(Kategori).filter_by(nama=nama).first()
            if k is None:
                k = Kategori(nama=nama)
                db.add(k)
                db.flush()
                print(f"+ kategori: {nama}")
            kategori_by_nama[nama] = k

        for judul, kat_nama, tahun, tautan in PROYEK:
            sudah = db.query(Proyek).filter_by(judul=judul).first()
            if sudah is not None:
                print(f"= sudah ada, dilewati: {judul}")
                continue
            db.add(
                Proyek(
                    judul=judul,
                    kategori_id=kategori_by_nama[kat_nama].id,
                    tahun=tahun,
                    tautan=tautan,
                )
            )
            print(f"+ proyek: {judul} ({kat_nama}, {tahun})")

        db.commit()
        print("Selesai. 5 kategori + 5 proyek terisi.")


if __name__ == "__main__":
    main()
