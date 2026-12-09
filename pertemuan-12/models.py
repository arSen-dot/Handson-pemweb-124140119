# models.py — Pertemuan 12, Bagian 2 & 4
# Satu class = satu tabel (gaya SQLAlchemy 2.0: Mapped + mapped_column).
# Kolom deskripsi di Matkul ditambahkan migrasi 0002;
# tabel kategori + proyek (Bagian 4) ditambahkan migrasi 0003.

from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database import Base


class Matkul(Base):
    __tablename__ = "matkul"

    id: Mapped[int] = mapped_column(primary_key=True)
    kode: Mapped[str] = mapped_column(String(12), unique=True)
    nama: Mapped[str] = mapped_column(String(100))
    sks: Mapped[int] = mapped_column()
    # Ditambahkan migrasi 0002_tambah_kolom_deskripsi.py (boleh kosong).
    deskripsi: Mapped[str | None] = mapped_column(String, default=None)


class Kategori(Base):
    """Bagian 4 — teknologi proyek (mis. React, Next.js, Python).

    Nama kategori disimpan sekali di tabel sendiri; proyek hanya
    menunjuk id-nya lewat foreign key, supaya salah ketik tidak
    melahirkan dua kategori berbeda.
    """

    __tablename__ = "kategori"

    id: Mapped[int] = mapped_column(primary_key=True)
    nama: Mapped[str] = mapped_column(String(100), unique=True)

    proyek: Mapped[list["Proyek"]] = relationship(
        back_populates="kategori", cascade="all, delete-orphan"
    )


class Proyek(Base):
    """Bagian 4 — satu item koleksi Portofolio Proyek (tema UTS)."""

    __tablename__ = "proyek"

    id: Mapped[int] = mapped_column(primary_key=True)
    judul: Mapped[str] = mapped_column(String(200))
    kategori_id: Mapped[int] = mapped_column(ForeignKey("kategori.id"))
    tahun: Mapped[int] = mapped_column()
    tautan: Mapped[str] = mapped_column(String(300))

    kategori: Mapped["Kategori"] = relationship(back_populates="proyek")
