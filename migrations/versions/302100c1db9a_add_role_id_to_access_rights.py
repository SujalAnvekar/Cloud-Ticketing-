"""add role id to access rights

Revision ID: 302100c1db9a
Revises: 1fe9004f7032
Create Date: 2026-12-08 16:31:27.649931

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '302100c1db9a'
down_revision: Union[str, Sequence[str], None] = '1fe9004f7032'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Add it nullable so existing access rows can be backfilled.
    op.add_column(
        "access_rights",
        sa.Column("role_id", sa.Uuid(), nullable=True),
    )

    # Copy each user's current role onto their access rows.
    op.execute("""
        UPDATE access_rights AS ar
        SET role_id = login.role_id
        FROM login
        WHERE ar.user_id = login.id
    """)

    op.alter_column(
        "access_rights",
        "role_id",
        existing_type=sa.Uuid(),
        nullable=False,
    )

    op.create_foreign_key(
        "fk_access_rights_role_id_roles",
        "access_rights",
        "roles",
        ["role_id"],
        ["id"],
    )


def downgrade() -> None:
    op.drop_constraint(
        "fk_access_rights_role_id_roles",
        "access_rights",
        type_="foreignkey",
    )
    op.drop_column("access_rights", "role_id")