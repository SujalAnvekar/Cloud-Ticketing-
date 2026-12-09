"""make access rights user specific

Revision ID: c89a1afc87fc
Revises: 657e96ccb57e
Create Date: 2026-12-08 15:57:42.477705

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'c89a1afc87fc'
down_revision: Union[str, Sequence[str], None] = '657e96ccb57e'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.drop_constraint(
        "uq_role_menu_permission",
        "access_rights",
        type_="unique",
    )
    op.drop_constraint(
        "access_rights_role_id_fkey",
        "access_rights",
        type_="foreignkey",
    )
    op.drop_column("access_rights", "role_id")

    op.add_column(
        "access_rights",
        sa.Column("user_id", sa.Uuid(), nullable=False),
    )
    op.create_unique_constraint(
        "uq_user_menu_permission",
        "access_rights",
        ["user_id", "menu_id", "permission_id"],
    )
    op.create_foreign_key(
        "fk_access_rights_user_id_login",
        "access_rights",
        "login",
        ["user_id"],
        ["id"],
    )


def downgrade() -> None:
    bind = op.get_bind()
    row_count = bind.execute(
        sa.text("SELECT COUNT(*) FROM access_rights")
    ).scalar_one()

    if row_count:
        raise RuntimeError(
            "Cannot downgrade while user access-right records exist."
        )

    op.drop_constraint(
        "fk_access_rights_user_id_login",
        "access_rights",
        type_="foreignkey",
    )
    op.drop_constraint(
        "uq_user_menu_permission",
        "access_rights",
        type_="unique",
    )
    op.drop_column("access_rights", "user_id")

    op.add_column(
        "access_rights",
        sa.Column("role_id", sa.Uuid(), nullable=False),
    )
    op.create_unique_constraint(
        "uq_role_menu_permission",
        "access_rights",
        ["role_id", "menu_id", "permission_id"],
    )
    op.create_foreign_key(
        "access_rights_role_id_fkey",
        "access_rights",
        "roles",
        ["role_id"],
        ["id"],
    )