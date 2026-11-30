"""add roles table and role_id

Revision ID: f6563137d878
Revises: 7f3e07c52c8b
Create Date: 2026-11-30 15:07:04.668712

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'f6563137d878'
down_revision: Union[str, Sequence[str], None] = '7f3e07c52c8b'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute("""
        CREATE TABLE IF NOT EXISTS roles (
            id SERIAL PRIMARY KEY,
            role VARCHAR(50) NOT NULL UNIQUE
        )
    """)

    op.add_column("login", sa.Column("role_id", sa.Integer(), nullable=True))

    op.create_foreign_key(
        "fk_login_role_id_roles",
        "login",
        "roles",
        ["role_id"],
        ["id"],
    )
    
def downgrade() -> None:
    op.drop_constraint(
        "fk_login_role_id_roles",
        "login",
        type_="foreignkey",
    )
    op.drop_column("login", "role_id")
    op.drop_table("roles")
    # ### end Alembic commands ###
