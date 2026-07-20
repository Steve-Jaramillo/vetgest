"""add_created_at_desc_indexes

Revision ID: 20f50afa1645
Revises: 69a78a4861e1
Create Date: 2026-07-20 02:18:24.539243

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa


revision: str = '20f50afa1645'
down_revision: Union[str, None] = '69a78a4861e1'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_index('ix_mascotas_created_at', 'mascotas', [sa.text('created_at DESC')])
    op.create_index('ix_propietarios_created_at', 'propietarios', [sa.text('created_at DESC')])


def downgrade() -> None:
    op.drop_index('ix_mascotas_created_at', table_name='mascotas')
    op.drop_index('ix_propietarios_created_at', table_name='propietarios')
