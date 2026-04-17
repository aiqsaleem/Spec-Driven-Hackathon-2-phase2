"""add_performance_indexes_to_tasks

Revision ID: 011
Revises: 010
Create Date: 2026-04-17

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '011'
down_revision = '010'
branch_labels = None
depends_on = None


def upgrade():
    # Add performance indexes to tasks table
    op.create_index('ix_tasks_user_id_completed', 'tasks', ['user_id', 'completed'], unique=False)
    op.create_index('ix_tasks_user_id_due_date', 'tasks', ['user_id', 'due_date'], unique=False)
    op.create_index('ix_tasks_user_id_priority', 'tasks', ['user_id', 'priority'], unique=False)
    op.create_index('ix_tasks_created_at', 'tasks', ['created_at'], unique=False)
    op.create_index('ix_tasks_completed_at', 'tasks', ['completed_at'], unique=False)


def downgrade():
    # Remove performance indexes
    op.drop_index('ix_tasks_completed_at', table_name='tasks')
    op.drop_index('ix_tasks_created_at', table_name='tasks')
    op.drop_index('ix_tasks_user_id_priority', table_name='tasks')
    op.drop_index('ix_tasks_user_id_due_date', table_name='tasks')
    op.drop_index('ix_tasks_user_id_completed', table_name='tasks')
