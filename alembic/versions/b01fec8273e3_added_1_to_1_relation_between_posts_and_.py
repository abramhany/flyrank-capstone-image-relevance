"""added 1 to 1 relation between posts and postembedding

Revision ID: b01fec8273e3
Revises: 06abe546917a
Create Date: 2026-12-23 23:27:44.491355

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'b01fec8273e3'
down_revision: Union[str, Sequence[str], None] = '06abe546917a'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    pass


def downgrade() -> None:
    """Downgrade schema."""
    pass
