"""changing login type to string

Revision ID: 712c5b8f3a9b
Revises: 344a206f85b1
Create Date: 2026-12-07 17:23:36.241554

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = '712c5b8f3a9b'
down_revision: Union[str, Sequence[str], None] = '344a206f85b1'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.alter_column(
        "login",
        "type",
        existing_type=postgresql.ENUM(
            "admin", "user", "operator", name="user_roles"
        ),
        type_=sa.String(length=50),
        existing_nullable=False,
        postgresql_using='"type"::text',
    )


def downgrade() -> None:
    op.alter_column(
        "login",
        "type",
        existing_type=sa.String(length=50),
        type_=postgresql.ENUM(
            "admin", "user", "operator", name="user_roles"
        ),
        existing_nullable=False,
        postgresql_using='"type"::user_roles',
    )