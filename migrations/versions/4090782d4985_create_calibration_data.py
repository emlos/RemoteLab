"""create calibration-data

Revision ID: 4090782d4985
Revises: 68ec112e49c9
Create Date: 2026-12-11 11:56:04.152874

"""
from time import timezone
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from psycopg import postgres
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = '4090782d4985'
down_revision: Union[str, Sequence[str], None] = '68ec112e49c9'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "calibration_data",
        sa.Column("id", sa.BigInteger(), sa.Identity(always=True), primary_key=True),
        sa.Column("participantCode", sa.Text(),sa.ForeignKey("participation_codes.participantCode"), nullable=False),
        sa.Column("study_id", sa.BigInteger(), sa.ForeignKey("experiment_config.id"), nullable=False),
        sa.Column("saved_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("CURRENT_TIMESTAMP")),
        sa.Column("type", sa.Text(), nullable=False),
        sa.Column("samples", postgresql.JSONB(), nullable=False),
        sa.Column("is_deleted", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("deleted_on", sa.DateTime(timezone=True)),
        sa.CheckConstraint(
            """
            (is_deleted = FALSE and deleted_on is NULL)
            OR
            (is_deleted = TRUE and deleted_on is NOT NULL)
            """,
            name="ck_calibration_data_deleted_consistency"
        )
    )


def downgrade() -> None:
    op.drop_table("calibration_data")
