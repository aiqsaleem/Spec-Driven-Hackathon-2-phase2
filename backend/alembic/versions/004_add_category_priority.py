"""add category and priority to tasks

Revision ID: 004
Revises: 003
Create Date: 2026-02-24

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '004'
down_revision = '003'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Add category column with default value
    op.add_column('tasks', sa.Column('category', sa.String(), nullable=False, server_default='personal'))

    # Add priority column with default value
    op.add_column('tasks', sa.Column('priority', sa.String(), nullable=False, server_default='medium'))


def downgrade() -> None:
    # Remove category and priority columns
    op.drop_column('tasks', 'priority')
    op.drop_column('tasks', 'category')
