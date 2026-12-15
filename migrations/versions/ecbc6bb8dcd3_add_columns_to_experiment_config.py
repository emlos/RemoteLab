"""add columns to experiment config

Revision ID: ecbc6bb8dcd3
Revises: bbfc3c7639b9
Create Date: 2026-12-15 19:40:05.887745

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from pydantic_core.core_schema import nullable_schema
from sqlalchemy import null

# revision identifiers, used by Alembic.
revision: str = 'ecbc6bb8dcd3'
down_revision: Union[str, Sequence[str], None] = 'bbfc3c7639b9'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "experiment_config",
        sa.Column("is_deleted",
                  sa.Boolean(),
                  nullable=False,
                  server_default=sa.false()
                 )
    )
    op.add_column(
        "experiment_config",
        sa.Column("deleted_on",
                  sa.DateTime(timezone=True),
                  nullable=True)
    )

    op.create_check_constraint(
        "ck_experiment_config_deleted_consistency",
        "experiment_config",
        """
        (is_deleted = FALSE and deleted_on is NULL)
        OR
        (is_deleted = TRUE and deleted_on is NOT NULL)
        """
    )


def downgrade() -> None:
    op.drop_constraint(
        "ck_experiment_config_deleted_consistency",
        "experiment_config",
        type_="check"
    )
    op.drop_column("experiment_config", "deleted_on")
    op.drop_column("experiment_config", "is_deleted")
