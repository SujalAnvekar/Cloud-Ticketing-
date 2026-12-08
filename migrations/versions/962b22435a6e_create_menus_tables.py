"""create menus tables

Revision ID: 962b22435a6e
Revises: 96542fc64a2b
Create Date: 2026-12-03 15:57:22.487216

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy import inspect


# revision identifiers, used by Alembic.
revision: str = '962b22435a6e'
down_revision: Union[str, Sequence[str], None] = '96542fc64a2b'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "menus",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("name", sa.String(length=100), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_menus_id", "menus", ["id"], unique=False)


def downgrade() -> None:
    op.drop_index("ix_menus_id", table_name="menus")
    op.drop_table("menus")
