"""seed permission values

Revision ID: 20afe5667387
Revises: b7a10c538121
Create Date: 2026-12-07 10:13:57.530012

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from uuid import uuid4


# revision identifiers, used by Alembic.
revision: str = '20afe5667387'
down_revision: Union[str, Sequence[str], None] = 'b7a10c538121'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    permissions = sa.table(
        "permissions",
        sa.column("id", sa.Uuid()),
        sa.column("name", sa.String(length=20)),
    )

    op.bulk_insert(
        permissions,
        [
            {"id": uuid4(), "name": "read"},
            {"id": uuid4(), "name": "create"},
            {"id": uuid4(), "name": "update"},
            {"id": uuid4(), "name": "delete"},
        ],
    )


def downgrade() -> None:
    op.execute(
        sa.text(
            "DELETE FROM permissions "
            "WHERE name IN ('read', 'create', 'update', 'delete')"
        )
    )