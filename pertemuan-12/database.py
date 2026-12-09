# database.py — Pertemuan 12, Bagian 2 & 3
# Engine + session SQLAlchemy 2.0. URL dibaca dari .env,
# password TIDAK pernah ditulis langsung di kode.

import os

from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

load_dotenv()

DATABASE_URL = os.environ.get(
    "DATABASE_URL",
    "postgresql+psycopg://postgres:postgres@localhost:5432/krs_124140119",
)

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


class Base(DeclarativeBase):
    pass


def get_db():
    """Satu session per request: yield ke endpoint, lalu tutup.

    Dipakai FastAPI lewat Depends(get_db). Setelah respons dikirim,
    eksekusi kembali ke sini dan blok `with` menutup session-nya.
    """
    with SessionLocal() as db:
        yield db
