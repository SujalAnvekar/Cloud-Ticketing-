"""seed initial roles

Revision ID: 9cea9a49bcda
Revises: f6563137d878
Create Date: 2026-11-30 15:22:00.945885

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '9cea9a49bcda'
down_revision: Union[str, Sequence[str], None] = 'f6563137d878'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute("""
        INSERT INTO roles (role)
        VALUES ('admin'), ('user'), ('operator')
        ON CONFLICT (role) DO NOTHING
    """)


def downgrade() -> None:
    op.execute("""
        DELETE FROM roles
        WHERE role IN ('admin', 'user', 'operator')
    """)


def downgrade() -> None:
    op.execute("""
        DELETE FROM roles
        WHERE role IN ('admin', 'user', 'operator')
    """)