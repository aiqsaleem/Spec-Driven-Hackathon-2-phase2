"""add completed_at to tasks

Revision ID: 006
Revises: 005
Create Date: 2026-04-14

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '006'
down_revision = '005'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Add completed_at column to tasks table
    op.add_column('tasks', sa.Column('completed_at', sa.DateTime(), nullable=True))


def downgrade() -> None:
    # Remove completed_at column from tasks table
    op.drop_column('tasks', 'completed_at')
