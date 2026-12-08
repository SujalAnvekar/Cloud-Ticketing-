"""make menu names unique

Revision ID: cd1237906818
Revises: 962b22435a6e
Create Date: 2026-12-03 17:55:41.503090

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'cd1237906818'
down_revision: Union[str, Sequence[str], None] = '962b22435a6e'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_unique_constraint("uq_menus_name", "menus", ["name"])


def downgrade() -> None:
    op.drop_constraint("uq_menus_name", "menus", type_="unique")