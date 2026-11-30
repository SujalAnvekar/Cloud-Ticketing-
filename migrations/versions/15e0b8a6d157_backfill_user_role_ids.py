"""backfill user role ids

Revision ID: 15e0b8a6d157
Revises: 9cea9a49bcda
Create Date: 2026-11-30 15:49:27.499669

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '15e0b8a6d157'
down_revision: Union[str, Sequence[str], None] = '9cea9a49bcda'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute("""
        UPDATE login
        SET role_id = roles.id
        FROM roles
        WHERE roles.role = login."type"::text
          AND login.role_id IS NULL
    """)


def downgrade() -> None:
    op.execute("""
        UPDATE login
        SET role_id = NULL
        FROM roles
        WHERE roles.id = login.role_id
          AND roles.role = login."type"::text
    """)