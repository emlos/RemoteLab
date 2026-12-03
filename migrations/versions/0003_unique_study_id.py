"""Ensure each study ID identifies one stored config.

Revision ID: 0003_unique_study_id
Revises: 2975b288b657
"""

from alembic import op
import sqlalchemy as sa


revision = "0003_unique_study_id"
down_revision = "2975b288b657"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_index(
        "uq_experiments_study_id",
        "experiments",
        [sa.text("(config #>> '{plan,studyId}')")],
        unique=True,
        postgresql_where=sa.text("config #>> '{plan,studyId}' IS NOT NULL"),
    )


def downgrade() -> None:
    op.drop_index("uq_experiments_study_id", table_name="experiments")
