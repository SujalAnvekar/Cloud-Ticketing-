"""convert role ids to uuid

Revision ID: 96542fc64a2b
Revises: 38c582db4f0e
Create Date: 2026-12-01 17:06:57.510775
"""

from typing import Sequence, Union
from uuid import uuid4

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "96542fc64a2b"
down_revision: Union[str, Sequence[str], None] = "38c582db4f0e"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    bind = op.get_bind()

    # Assign each existing role a UUID while retaining its integer ID for now.
    op.add_column("roles", sa.Column("uuid_id", sa.Uuid(), nullable=True))

    role_rows = bind.execute(
        sa.text("SELECT id FROM roles ORDER BY id")
    ).fetchall()

    for row in role_rows:
        bind.execute(
            sa.text("UPDATE roles SET uuid_id = :uuid_id WHERE id = :old_id"),
            {"uuid_id": uuid4(), "old_id": row.id},
        )

    # Add a temporary UUID column for login role references.
    op.add_column("login", sa.Column("role_id_uuid", sa.Uuid(), nullable=True))

    # Preserve existing role links.
    op.execute("""
        UPDATE login
        SET role_id_uuid = roles.uuid_id
        FROM roles
        WHERE login.role_id = roles.id
    """)

    # Fill any remaining nulls by matching the login type to the role name.
    op.execute("""
        UPDATE login
        SET role_id_uuid = roles.uuid_id
        FROM roles
        WHERE login.role_id_uuid IS NULL
          AND roles.role = CAST(login."type" AS TEXT)
    """)

    unassigned = bind.execute(
        sa.text("SELECT COUNT(*) FROM login WHERE role_id_uuid IS NULL")
    ).scalar_one()

    if unassigned:
        raise RuntimeError(
            f"{unassigned} login rows could not be matched to a role"
        )

    op.drop_constraint(
        "fk_login_role_id_roles",
        "login",
        type_="foreignkey",
    )
    op.drop_column("login", "role_id")

    op.drop_constraint("roles_pkey", "roles", type_="primary")
    op.drop_column("roles", "id")
    op.alter_column(
        "roles",
        "uuid_id",
        new_column_name="id",
        existing_type=sa.Uuid(),
        nullable=False,
    )
    op.create_primary_key("roles_pkey", "roles", ["id"])
    op.create_index("ix_roles_id", "roles", ["id"], unique=False)

    op.alter_column(
        "login",
        "role_id_uuid",
        new_column_name="role_id",
        existing_type=sa.Uuid(),
        nullable=False,
    )
    op.create_foreign_key(
        "fk_login_role_id_roles",
        "login",
        "roles",
        ["role_id"],
        ["id"],
    )


def downgrade() -> None:
    bind = op.get_bind()

    # Create replacement integer IDs and preserve login role links.
    op.add_column("roles", sa.Column("legacy_id", sa.Integer(), nullable=True))

    role_rows = bind.execute(
        sa.text("SELECT id FROM roles ORDER BY role")
    ).fetchall()

    for new_id, row in enumerate(role_rows, start=1):
        bind.execute(
            sa.text("UPDATE roles SET legacy_id = :new_id WHERE id = :uuid_id"),
            {"new_id": new_id, "uuid_id": row.id},
        )

    op.add_column(
        "login",
        sa.Column("legacy_role_id", sa.Integer(), nullable=True),
    )
    op.execute("""
        UPDATE login
        SET legacy_role_id = roles.legacy_id
        FROM roles
        WHERE login.role_id = roles.id
    """)

    op.drop_constraint(
        "fk_login_role_id_roles",
        "login",
        type_="foreignkey",
    )
    op.drop_column("login", "role_id")

    op.drop_index("ix_roles_id", table_name="roles")
    op.drop_constraint("roles_pkey", "roles", type_="primary")
    op.drop_column("roles", "id")
    op.alter_column(
        "roles",
        "legacy_id",
        new_column_name="id",
        existing_type=sa.Integer(),
        nullable=False,
    )
    op.create_primary_key("roles_pkey", "roles", ["id"])
    op.create_index("ix_roles_id", "roles", ["id"], unique=False)

    # Restore integer autoincrement behavior for roles.id.
    op.execute("CREATE SEQUENCE roles_id_seq")
    op.execute(
        "ALTER TABLE roles ALTER COLUMN id "
        "SET DEFAULT nextval('roles_id_seq')"
    )
    op.execute("ALTER SEQUENCE roles_id_seq OWNED BY roles.id")
    op.execute("""
        SELECT setval(
            'roles_id_seq',
            COALESCE(MAX(id), 1),
            COUNT(*) > 0
        )
        FROM roles
    """)

    op.alter_column(
        "login",
        "legacy_role_id",
        new_column_name="role_id",
        existing_type=sa.Integer(),
        nullable=True,
    )
    op.create_foreign_key(
        "fk_login_role_id_roles",
        "login",
        "roles",
        ["role_id"],
        ["id"],
    )