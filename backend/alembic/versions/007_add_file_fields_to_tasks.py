"""add file fields to tasks

Revision ID: 007
Revises: 006
Create Date: 2026-04-14

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '007'
down_revision = '006'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Add file-related columns to tasks table
    op.add_column('tasks', sa.Column('file_name', sa.String(length=255), nullable=True))
    op.add_column('tasks', sa.Column('file_path', sa.String(length=500), nullable=True))
    op.add_column('tasks', sa.Column('file_size', sa.Integer(), nullable=True))
    op.add_column('tasks', sa.Column('file_type', sa.String(length=100), nullable=True))


def downgrade() -> None:
    # Remove file-related columns from tasks table
    op.drop_column('tasks', 'file_type')
    op.drop_column('tasks', 'file_size')
    op.drop_column('tasks', 'file_path')
    op.drop_column('tasks', 'file_name')
