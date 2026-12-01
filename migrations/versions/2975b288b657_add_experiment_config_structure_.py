"""add experiment config structure constraint

Revision ID: 2975b288b657
Revises: 0001_create_experiments
Create Date: 2026-11-30 20:44:29.357889

"""
from typing import Sequence, Union

from alembic import op


# revision identifiers, used by Alembic.
revision: str = '2975b288b657'
down_revision: Union[str, Sequence[str], None] = '0001_create_experiments'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_check_constraint(
        "ck_experiments_config_structure",
        "experiments",
        """
        jsonb_typeof(config) = 'object'
        AND config ?& array [
            'schemaVersion',
            'exportedAt',
            'plan',
            'study',
            'measurements',
            'steps'
        ]
        AND jsonb_typeof(config->'schemaVersion') = 'string'
        AND jsonb_typeof(config->'exportedAt') = 'string'
        AND jsonb_typeof(config->'plan') = 'object'
        AND jsonb_typeof(config->'study') = 'object'
        AND jsonb_typeof(config->'measurements') = 'object'
        AND jsonb_typeof(config->'steps') = 'array'
        """
    )


def downgrade() -> None:
    op.drop_constraint(
        "ck_experiments_config_structure",
        "experiments",
        type_="check"
    )
