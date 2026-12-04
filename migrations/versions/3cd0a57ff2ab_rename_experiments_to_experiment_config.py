"""rename experiments to experiment_config

Revision ID: 3cd0a57ff2ab
Revises: 0003_unique_study_id
Create Date: 2026-12-04 22:32:01.124141

"""
from typing import Sequence, Union

from alembic import op


# revision identifiers, used by Alembic.
revision: str = '3cd0a57ff2ab'
down_revision: Union[str, Sequence[str], None] = '0003_unique_study_id'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.rename_table("experiments", "experiment_config")


def downgrade() -> None:
    op.rename_table("experiment_config", "experiments")
