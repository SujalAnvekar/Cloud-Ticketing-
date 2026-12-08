"""create access rights table

Revision ID: 344a206f85b1
Revises: 20afe5667387
Create Date: 2026-12-07 10:57:36.169206

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '344a206f85b1'
down_revision: Union[str, Sequence[str], None] = '20afe5667387'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.drop_constraint(
        "uq_role_menu_permission",
        "access_rights",
        type_="unique",
    )
    op.drop_constraint(
        "access_rights_permissions_id_fkey",
        "access_rights",
        type_="foreignkey",
    )

    op.alter_column(
        "access_rights",
        "permissions_id",
        new_column_name="permission_id",
        existing_type=sa.Uuid(),
        nullable=False,
    )

    op.create_unique_constraint(
        "uq_role_menu_permission",
        "access_rights",
        ["role_id", "menu_id", "permission_id"],
    )
    op.create_foreign_key(
        "fk_access_rights_permission_id_permissions",
        "access_rights",
        "permissions",
        ["permission_id"],
        ["id"],
    )


def downgrade() -> None:
    op.drop_constraint(
        "fk_access_rights_permission_id_permissions",
        "access_rights",
        type_="foreignkey",
    )
    op.drop_constraint(
        "uq_role_menu_permission",
        "access_rights",
        type_="unique",
    )

    op.alter_column(
        "access_rights",
        "permission_id",
        new_column_name="permissions_id",
        existing_type=sa.Uuid(),
        nullable=False,
    )

    op.create_unique_constraint(
        "uq_role_menu_permission",
        "access_rights",
        ["role_id", "menu_id", "permissions_id"],
    )
    op.create_foreign_key(
        "access_rights_permissions_id_fkey",
        "access_rights",
        "permissions",
        ["permissions_id"],
        ["id"],
    )