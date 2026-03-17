"""cascade delete message replies

Revision ID: 3fa98df5f979
Revises: fa62c195cf32
Create Date: 2026-01-30 12:46:51.217285

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '3fa98df5f979'
down_revision: Union[str, Sequence[str], None] = 'fa62c195cf32'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    pass


def downgrade() -> None:
    """Downgrade schema."""
    pass
