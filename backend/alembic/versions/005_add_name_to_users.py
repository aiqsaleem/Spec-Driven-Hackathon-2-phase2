"""add name to users

Revision ID: 005
Revises: 004
Create Date: 2026-02-25

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '005'
down_revision = '004'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Add name column to users table
    op.add_column('users', sa.Column('name', sa.String(length=255), nullable=False, server_default=''))

    # Remove server default after adding the column
    op.alter_column('users', 'name', server_default=None)


def downgrade() -> None:
    # Remove name column from users table
    op.drop_column('users', 'name')
