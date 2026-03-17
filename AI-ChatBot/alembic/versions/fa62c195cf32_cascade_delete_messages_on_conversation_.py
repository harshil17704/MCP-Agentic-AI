"""cascade delete messages on conversation delete

Revision ID: fa62c195cf32
Revises: 2aa90efb7918
Create Date: 2026-01-30 12:40:04.358157

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'fa62c195cf32'
down_revision: Union[str, Sequence[str], None] = '2aa90efb7918'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    pass


def downgrade() -> None:
    """Downgrade schema."""
    pass
