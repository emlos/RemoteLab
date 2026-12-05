"""create participation_codes

Revision ID: 68ec112e49c9
Revises: 3cd0a57ff2ab
Create Date: 2026-12-05 15:11:38.497365

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '68ec112e49c9'
down_revision: Union[str, Sequence[str], None] = '3cd0a57ff2ab'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_table(
        "participation_codes",
        sa.Column("participantCode", sa.Text(), primary_key=True),
        sa.Column(
            "study_id",
            sa.BigInteger(),
            sa.ForeignKey("experiment_config.id"),
            nullable=False,
        ),
        sa.Column("valid", sa.Boolean(), nullable=False, server_default=sa.true()),
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_table("participation_codes")
