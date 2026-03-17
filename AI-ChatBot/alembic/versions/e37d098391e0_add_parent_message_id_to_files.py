"""add parent_message_id to files

Revision ID: e37d098391e0
Revises: d289447f346d
Create Date: 2026-02-05 10:17:47.048568

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'e37d098391e0'
down_revision: Union[str, Sequence[str], None] = 'd289447f346d'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    pass


def downgrade() -> None:
    """Downgrade schema."""
    pass
