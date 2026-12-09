# coba.py — Pertemuan 12, Bagian 2
# Baca dan tulis PostgreSQL tanpa FastAPI.
#
# Jalankan:  python coba.py            (dengan commit — data tersimpan)
#            python coba.py --no-commit (TANPA commit — data tidak tersimpan)
#
# Kenapa menjalankan `python coba.py` dua kali datanya tetap ada?
#   1. db.commit() menutup transaksi dan MENULIS permanen ke
#      PostgreSQL. Sekali commit, data hidup di basis data — bukan
#      di memori proses — jadi server mati pun datanya tetap ada.
#   2. Kolom `kode` di tabel matkul UNIQUE. Pada run kedua,
#      INSERT yang sama ditolak PostgreSQL (IntegrityError).
#      Script ini menangkap error itu, melakukan rollback, lalu
#      melapor — tanpa menghapus atau menduplikasi data lama.
#      Jadi data dari run pertama tetap utuh, tidak bertambah ganda.
#
# Kenapa --no-commit tidak menyimpan apa-apa?
#   Session adalah SATU transaksi. Tanpa commit, saat session
#   ditutup (keluar dari blok `with`), transaksi di-rollback
#   diam-diam: INSERT dibatalkan, tanpa error, tanpa jejak.
#   Inilah jebakan klasik "POST balas 201 tapi data tidak ada di psql".

import argparse

from sqlalchemy import String, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column

from database import engine


class BaseBag1(DeclarativeBase):
    """Base khusus Bagian 2 — JANGAN import models.Matkul di sini.

    Bagian 2 berjalan di atas skema Bagian 1 (schema.sql), yang tabel
    matkul-nya HANYA punya id/kode/nama/sks. Kolom `deskripsi` baru ada
    setelah migrasi 0002 di Bagian 3, jadi model final di models.py
    (yang sudah punya deskripsi) akan error di sini:
    `column matkul.deskripsi does not exist`.
    Karena itu coba.py memetakan tabel yang sama dengan 4 kolom saja.
    """


class Matkul(BaseBag1):
    __tablename__ = "matkul"
    id: Mapped[int] = mapped_column(primary_key=True)
    kode: Mapped[str] = mapped_column(String(12), unique=True)
    nama: Mapped[str]
    sks: Mapped[int]


def main() -> None:
    parser = argparse.ArgumentParser(description="Coba baca/tulis matkul.")
    parser.add_argument(
        "--no-commit",
        action="store_true",
        help="Tambah matkul TANPA commit (bukti data tidak tersimpan).",
    )
    args = parser.parse_args()

    with Session(engine) as db:
        # 1) Cetak mata kuliah ber-SKS 3, urut nama.
        print("== Mata kuliah 3 SKS (urut nama) ==")
        stmt = select(Matkul).where(Matkul.sks == 3).order_by(Matkul.nama)
        for m in db.scalars(stmt):
            print(f"  {m.kode}  {m.nama}  ({m.sks} SKS)")

        # 2) Tambah satu mata kuliah.
        if args.no_commit:
            # Eksperimen tanpa commit: matkul BERBEDA supaya tidak
            # tertukar dengan data run normal di atas.
            baru = Matkul(
                kode="IF25-22018",
                nama="Pemrograman Mobile",
                sks=3,
            )
            db.add(baru)
            print(
                "\n[TANPA COMMIT] Matkul ditambahkan ke session saja: "
                f"{baru.kode} {baru.nama}."
            )
            print(
                "Tidak ada db.commit(), jadi saat session ditutup transaksi "
                "di-rollback dan baris ini TIDAK akan terlihat di psql "
                "maupun di run berikutnya."
            )
            return

        baru = Matkul(
            kode="IF25-22017",
            nama="Kecerdasan Buatan",
            sks=3,
        )
        db.add(baru)
        try:
            db.commit()
        except IntegrityError:
            db.rollback()
            print(
                "\nKode IF25-22017 sudah ada (UNIQUE menolak duplikat). "
                "Run kedua ini tidak menambah data baru — "
                "data dari run pertama tetap tersimpan di PostgreSQL."
            )
            return
        db.refresh(baru)
        print(f"\nMatkul baru tersimpan (id dari SERIAL: {baru.id}).")
        print(
            "Jalankan lagi `python coba.py`: data tetap ada, "
            "karena commit sudah menulisnya permanen ke PostgreSQL."
        )


if __name__ == "__main__":
    main()
