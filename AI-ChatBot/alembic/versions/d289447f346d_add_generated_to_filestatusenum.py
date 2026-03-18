"""add generated to filestatusenum

Revision ID: d289447f346d
Revises: 20926d8ddafa
Create Date: 2026-02-04 15:16:58.989906

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'd289447f346d'
down_revision: Union[str, Sequence[str], None] = '20926d8ddafa'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    pass


def downgrade() -> None:
    """Downgrade schema."""
    pass
