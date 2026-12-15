"""create emotion_results

Revision ID: bbfc3c7639b9
Revises: 4090782d4985
Create Date: 2026-12-15 17:46:54.501221

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


# revision identifiers, used by Alembic.
revision: str = 'bbfc3c7639b9'
down_revision: Union[str, Sequence[str], None] = '4090782d4985'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "emotion_results",
        sa.Column("id", sa.BigInteger(), sa.Identity(always=True), primary_key=True),
        sa.Column(
            "participantCode",
            sa.Text(),
            sa.ForeignKey("participation_codes.participantCode"),
            nullable=False,
        ),
        sa.Column(
            "study_id",
            sa.BigInteger(),
            sa.ForeignKey("experiment_config.id"),
            nullable=False,
        ),
        sa.Column(
            "saved_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("CURRENT_TIMESTAMP"),
        ),
        sa.Column("timestamp_ms", sa.BigInteger(), nullable=False),
        sa.Column("quality_status", sa.Text(), nullable=False),
        sa.Column("dominant_emotion", sa.Text(), nullable=False),
        sa.Column("emotions", postgresql.JSONB(), nullable=False),
        sa.Column("is_deleted", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("deleted_on", sa.DateTime(timezone=True)),
        sa.CheckConstraint(
            """
            (is_deleted = FALSE and deleted_on is NULL)
            OR
            (is_deleted = TRUE and deleted_on is NOT NULL)
            """,
            name="ck_emotion_results_deleted_consistency",
        ),
    )


def downgrade() -> None:
    op.drop_table("emotion_results")
