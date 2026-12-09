"""add role id to access rights

Revision ID: 1fe9004f7032
Revises: c89a1afc87fc
Create Date: 2026-12-08 16:29:55.700179

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '1fe9004f7032'
down_revision: Union[str, Sequence[str], None] = 'c89a1afc87fc'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    pass


def downgrade() -> None:
    pass