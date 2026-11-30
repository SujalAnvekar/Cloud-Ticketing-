"""correct login role id backfill

Revision ID: 38c582db4f0e
Revises: 1886dddca431
Create Date: 2026-11-30 15:56:17.326944

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '38c582db4f0e'
down_revision: Union[str, Sequence[str], None] = '1886dddca431'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    result = op.get_bind().execute(sa.text("""
        UPDATE login
        SET role_id = roles.id
        FROM roles
        WHERE roles.role = CAST(login."type" AS TEXT)
          AND login.role_id IS NULL
    """))
    print(f"Backfilled role_id for {result.rowcount} login rows")


def downgrade() -> None:
    pass
