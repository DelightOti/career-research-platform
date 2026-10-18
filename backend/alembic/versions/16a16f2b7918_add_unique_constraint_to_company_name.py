"""add unique constraint to company name

Revision ID: 16a16f2b7918
Revises: e961ae5a724b
Create Date: 2026-10-17 23:22:29.778869

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '16a16f2b7918'
down_revision: Union[str, Sequence[str], None] = 'e961ae5a724b'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Add unique constraint to company names."""
    op.create_unique_constraint(
        'uq_companies_name',
        'companies',
        ['name']
    )


def downgrade() -> None:
    """Remove unique constraint from company names."""
    op.drop_constraint(
        'uq_companies_name',
        'companies',
        type_='unique'
    )
