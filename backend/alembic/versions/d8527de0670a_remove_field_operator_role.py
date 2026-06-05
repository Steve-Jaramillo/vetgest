"""remove_field_operator_role

Revision ID: d8527de0670a
Revises: 55acacc806d6
Create Date: 2026-05-19 11:03:58.960164

"""
from typing import Sequence, Union
from alembic import op


revision: str = 'd8527de0670a'
down_revision: Union[str, None] = '55acacc806d6'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute("DELETE FROM usuarios WHERE role = 'FIELD_OPERATOR'")
    op.execute("ALTER TYPE userrole RENAME TO userrole_old")
    op.execute("CREATE TYPE userrole AS ENUM('ADMIN', 'VETERINARIAN', 'ASSISTANT')")
    op.execute("ALTER TABLE usuarios ALTER COLUMN role TYPE userrole USING role::text::userrole")
    op.execute("DROP TYPE userrole_old")


def downgrade() -> None:
    op.execute("ALTER TYPE userrole RENAME TO userrole_old")
    op.execute("CREATE TYPE userrole AS ENUM('ADMIN', 'VETERINARIAN', 'ASSISTANT', 'FIELD_OPERATOR')")
    op.execute("ALTER TABLE usuarios ALTER COLUMN role TYPE userrole USING role::text::userrole")
    op.execute("DROP TYPE userrole_old")
