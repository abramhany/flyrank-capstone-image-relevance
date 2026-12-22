"""added 1 to 1 relation between tag and embedding

Revision ID: 78e0670d586c
Revises: 5d2e05a46cc9
Create Date: 2026-12-22 21:07:10.654529

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '78e0670d586c'
down_revision: Union[str, Sequence[str], None] = '5d2e05a46cc9'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    pass


def downgrade() -> None:
    """Downgrade schema."""
    pass
