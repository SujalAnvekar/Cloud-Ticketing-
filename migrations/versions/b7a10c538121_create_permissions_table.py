"""create permissions table

Revision ID: b7a10c538121
Revises: cd1237906818
Create Date: 2026-12-07 10:09:54.970449

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'b7a10c538121'
down_revision: Union[str, Sequence[str], None] = 'cd1237906818'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "permissions",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("name", sa.String(length=20), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("name"),
    )
    op.create_index("ix_permissions_id", "permissions", ["id"], unique=False)


def downgrade() -> None:
    op.drop_index("ix_permissions_id", table_name="permissions")
    op.drop_table("permissions")