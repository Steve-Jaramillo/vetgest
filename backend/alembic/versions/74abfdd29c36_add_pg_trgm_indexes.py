"""add_pg_trgm_indexes

Revision ID: 74abfdd29c36
Revises: 20f50afa1645
Create Date: 2026-07-20 06:06:45.892858

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa


revision: str = '74abfdd29c36'
down_revision: Union[str, None] = '20f50afa1645'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # pg_trgm debe activarse dentro de una transacción normal
    op.execute("CREATE EXTENSION IF NOT EXISTS pg_trgm")

    # CREATE INDEX CONCURRENTLY no puede ejecutarse dentro de una transacción.
    # Usamos autocommit_block para salir temporalmente del ámbito transaccional.
    with op.get_context().autocommit_block():
        op.execute(
            "CREATE INDEX CONCURRENTLY IF NOT EXISTS ix_propietarios_full_name_trgm "
            "ON propietarios USING gin (full_name gin_trgm_ops)"
        )
        op.execute(
            "CREATE INDEX CONCURRENTLY IF NOT EXISTS ix_mascotas_name_trgm "
            "ON mascotas USING gin (name gin_trgm_ops)"
        )


def downgrade() -> None:
    with op.get_context().autocommit_block():
        op.execute("DROP INDEX CONCURRENTLY IF EXISTS ix_mascotas_name_trgm")
        op.execute("DROP INDEX CONCURRENTLY IF EXISTS ix_propietarios_full_name_trgm")
    # No se dropea la extensión pg_trgm (puede estar en uso por otros componentes)
