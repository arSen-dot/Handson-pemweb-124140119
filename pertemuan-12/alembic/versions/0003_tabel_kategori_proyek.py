"""Buat tabel kategori dan proyek (Bagian 4 — Portofolio Proyek).

Revision ID: 0003
Revises: 0002
Create Date: 2026-12-08

kategori: teknologi proyek (React, Next.js, Python, Astro, TypeScript).
proyek:   satu item koleksi portofolio; kategori_id FK ke kategori.id.
          ON DELETE CASCADE: menghapus kategori ikut menghapus
          proyek di kategori itu (sesuai pola krs di Bagian 1).
"""

from alembic import op
import sqlalchemy as sa

revision = "0003"
down_revision = "0002"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "kategori",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("nama", sa.String(length=100), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("nama"),
    )
    op.create_table(
        "proyek",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("judul", sa.String(length=200), nullable=False),
        sa.Column("kategori_id", sa.Integer(), nullable=False),
        sa.Column("tahun", sa.Integer(), nullable=False),
        sa.Column("tautan", sa.String(length=300), nullable=False),
        sa.ForeignKeyConstraint(
            ["kategori_id"], ["kategori.id"], ondelete="CASCADE"
        ),
        sa.PrimaryKeyConstraint("id"),
    )


def downgrade() -> None:
    op.drop_table("proyek")
    op.drop_table("kategori")
