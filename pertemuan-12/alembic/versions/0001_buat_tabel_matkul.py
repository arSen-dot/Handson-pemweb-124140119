"""Buat tabel matkul (migrasi pertama).

Revision ID: 0001
Revises:
Create Date: 2026-12-08
"""

from alembic import op
import sqlalchemy as sa

revision = "0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "matkul",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("kode", sa.String(length=12), nullable=False),
        sa.Column("nama", sa.String(length=100), nullable=False),
        sa.Column("sks", sa.Integer(), nullable=False),
        sa.CheckConstraint("sks BETWEEN 1 AND 6", name="matkul_sks_check"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("kode"),
    )


def downgrade() -> None:
    op.drop_table("matkul")
