"""add due_date to tasks

Revision ID: 008
Revises: 007
Create Date: 2026-04-14

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '008'
down_revision = '007'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Add due_date column to tasks table
    op.add_column('tasks', sa.Column('due_date', sa.DateTime(), nullable=True))


def downgrade() -> None:
    # Remove due_date column from tasks table
    op.drop_column('tasks', 'due_date')
