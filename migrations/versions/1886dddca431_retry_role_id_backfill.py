"""retry role id backfill

Revision ID: 1886dddca431
Revises: 15e0b8a6d157
Create Date: 2026-11-30 15:53:42.037079

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '1886dddca431'
down_revision: Union[str, Sequence[str], None] = '15e0b8a6d157'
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
    """Downgrade schema."""
    pass
