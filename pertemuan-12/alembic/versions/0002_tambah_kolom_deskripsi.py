"""Tambah kolom deskripsi ke tabel matkul.

Revision ID: 0002
Revises: 0001
Create Date: 2026-12-08

Kolom ini nullable supaya baris lama (tanpa deskripsi) tetap valid.
"""

from alembic import op
import sqlalchemy as sa

revision = "0002"
down_revision = "0001"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("matkul", sa.Column("deskripsi", sa.String(), nullable=True))


def downgrade() -> None:
    op.drop_column("matkul", "deskripsi")
