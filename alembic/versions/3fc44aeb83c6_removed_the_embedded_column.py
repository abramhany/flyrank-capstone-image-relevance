"""removed the embedded column

Revision ID: 3fc44aeb83c6
Revises: 84da9314bcb4
Create Date: 2026-12-22 20:52:37.024330

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '3fc44aeb83c6'
down_revision: Union[str, Sequence[str], None] = '84da9314bcb4'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    pass


def downgrade() -> None:
    """Downgrade schema."""
    pass
