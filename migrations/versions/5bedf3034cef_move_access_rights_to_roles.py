"""move access rights to roles

Revision ID: 5bedf3034cef
Revises: 1029dff44289
Create Date: 2026-12-09 15:21:25.963156

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '5bedf3034cef'
down_revision: Union[str, Sequence[str], None] = '1029dff44289'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Users without roles have no menu permissions.
    op.execute("DELETE FROM access_rights WHERE role_id IS NULL")

    # Multiple users may have had the same grant through the same role.
    # Keep one copy for each role/menu/permission combination.
    op.execute("""
        DELETE FROM access_rights
        WHERE id IN (
            SELECT id
            FROM (
                SELECT id,
                       ROW_NUMBER() OVER (
                           PARTITION BY role_id, menu_id, permission_id
                           ORDER BY id
                       ) AS row_num
                FROM access_rights
            ) duplicates
            WHERE row_num > 1
        )
    """)

    op.drop_constraint(
        "uq_user_menu_permission",
        "access_rights",
        type_="unique",
    )
    op.drop_constraint(
        "fk_access_rights_user_id_login",
        "access_rights",
        type_="foreignkey",
    )
    op.drop_column("access_rights", "user_id")

    op.alter_column(
        "access_rights",
        "role_id",
        existing_type=sa.UUID(),
        nullable=False,
    )
    op.create_unique_constraint(
        "uq_role_menu_permission",
        "access_rights",
        ["role_id", "menu_id", "permission_id"],
    )

    # Existing roles should remain active after the new column is added.
    op.add_column(
        "roles",
        sa.Column(
            "is_active",
            sa.Boolean(),
            nullable=False,
            server_default=sa.true(),
        ),
    )
    op.alter_column(
        "roles",
        "is_active",
        existing_type=sa.Boolean(),
        existing_nullable=False,
        server_default=None,
    )


def downgrade() -> None:
    raise NotImplementedError(
        "This migration moves permissions from users to roles; "
        "the original user-specific grants cannot be reconstructed."
    )