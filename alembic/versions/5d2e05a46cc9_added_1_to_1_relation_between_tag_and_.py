"""added 1 to 1 relation between tag and embedding

Revision ID: 5d2e05a46cc9
Revises: 3fc44aeb83c6
Create Date: 2026-12-22 21:03:26.009540

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '5d2e05a46cc9'
down_revision: Union[str, Sequence[str], None] = '3fc44aeb83c6'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    pass


def downgrade() -> None:
    """Downgrade schema."""
    pass
