# Data Model: Backend Task Service

**Feature**: 002-task-service
**Date**: 2026-02-16
**Status**: Design Complete

## Overview

This document defines the data entities, relationships, constraints, and database schema for the Backend Task Service feature.

## Entity: Task

### Description

Represents a single work item that a user needs to track. Each task belongs to exactly one user and contains information about what needs to be done, whether it's complete, and when it was created/modified.

### Fields

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| `id` | UUID | PRIMARY KEY, NOT NULL, DEFAULT uuid_generate_v4() | Unique identifier for the task |
| `user_id` | UUID | FOREIGN KEY (users.id), NOT NULL, INDEX | Owner of the task (references User entity) |
| `title` | VARCHAR(500) | NOT NULL | What needs to be done (required) |
| `description` | TEXT | NULLABLE | Additional details about the task (optional) |
| `completed` | BOOLEAN | NOT NULL, DEFAULT FALSE | Whether the task is done |
| `created_at` | TIMESTAMP | NOT NULL, DEFAULT CURRENT_TIMESTAMP | When the task was created |
| `updated_at` | TIMESTAMP | NOT NULL, DEFAULT CURRENT_TIMESTAMP | When the task was last modified |

### Constraints

**Primary Key**:
- `id` - Ensures each task has a unique identifier

**Foreign Keys**:
- `user_id` REFERENCES `users(id)` ON DELETE CASCADE
  - Ensures referential integrity
  - Automatically deletes tasks when user is deleted
  - Prevents orphaned tasks

**Not Null Constraints**:
- `id` - Every task must have an identifier
- `user_id` - Every task must belong to a user
- `title` - Every task must have a title (business rule)
- `completed` - Completion status must be explicitly set (defaults to false)
- `created_at` - Audit trail requirement
- `updated_at` - Audit trail requirement

**Check Constraints**:
- `title` length > 0 - Prevents empty strings (enforced at application layer)
- `title` length <= 500 - Reasonable limit for task titles
- `description` length <= 5000 - Reasonable limit for task descriptions (enforced at application layer)

### Indexes

**Primary Index**:
- `PRIMARY KEY (id)` - Automatic B-tree index for unique lookups

**Secondary Indexes**:
- `INDEX ix_tasks_user_id (user_id)` - Optimizes user task list queries
- `INDEX ix_tasks_user_id_id (user_id, id)` - Optimizes single task lookups by user

**Index Rationale**:
- Every query filters by `user_id` first (data isolation requirement)
- Composite index `(user_id, id)` supports both list and single-task queries
- Single `user_id` index optimizes list queries when not filtering by id
- No index on `completed` - filtering by completion status not in current requirements

### Relationships

**Task → User (Many-to-One)**:
- Each task belongs to exactly one user
- Each user can have zero or many tasks
- Relationship enforced by foreign key constraint
- Cascade delete ensures cleanup when user is removed

**Cardinality**:
```
User (1) ←──── (N) Task
```

### State Transitions

**Completion Status**:
```
[New Task]
    ↓
completed = false (default)
    ↓
    ↔ (toggle)
    ↓
completed = true
```

**Lifecycle**:
```
[Created] → [Active] → [Completed] → [Deleted]
                ↑           ↓
                └───────────┘
              (can toggle back)
```

### Validation Rules

**Application-Level Validation** (enforced by SQLModel/Pydantic):
- `title` must not be empty string
- `title` must not exceed 500 characters
- `description` must not exceed 5000 characters (if provided)
- `user_id` must be valid UUID format
- `completed` must be boolean value

**Database-Level Validation** (enforced by PostgreSQL):
- `id` must be unique
- `user_id` must reference existing user
- NOT NULL constraints on required fields
- Data types must match column definitions

### SQLModel Implementation

```python
from sqlmodel import SQLModel, Field, Relationship
from datetime import datetime
from uuid import UUID, uuid4
from typing import Optional

class Task(SQLModel, table=True):
    """Task model representing a user's work item"""
    __tablename__ = "tasks"

    id: UUID = Field(default_factory=uuid4, primary_key=True)
    user_id: UUID = Field(foreign_key="users.id", index=True, nullable=False)
    title: str = Field(max_length=500, nullable=False)
    description: Optional[str] = Field(default=None, max_length=5000)
    completed: bool = Field(default=False, nullable=False)
    created_at: datetime = Field(default_factory=datetime.utcnow, nullable=False)
    updated_at: datetime = Field(default_factory=datetime.utcnow, nullable=False)

    # Indexes defined in migration
    __table_args__ = (
        Index('ix_tasks_user_id', 'user_id'),
        Index('ix_tasks_user_id_id', 'user_id', 'id'),
    )
```

## Entity Relationships Diagram

```
┌─────────────────────┐
│       User          │
│ (from auth layer)   │
├─────────────────────┤
│ id: UUID (PK)       │
│ email: VARCHAR      │
│ password_hash: STR  │
│ created_at: TS      │
│ updated_at: TS      │
└──────────┬──────────┘
           │
           │ 1
           │
           │ N
           │
┌──────────▼──────────┐
│       Task          │
├─────────────────────┤
│ id: UUID (PK)       │
│ user_id: UUID (FK)  │◄─── Foreign Key
│ title: VARCHAR(500) │
│ description: TEXT   │
│ completed: BOOLEAN  │
│ created_at: TS      │
│ updated_at: TS      │
└─────────────────────┘
```

## Database Migration

**Migration File**: `alembic/versions/003_create_tasks_table.py`

**Upgrade Operations**:
1. Create `tasks` table with all columns
2. Add foreign key constraint to `users.id`
3. Create index on `user_id`
4. Create composite index on `(user_id, id)`

**Downgrade Operations**:
1. Drop indexes
2. Drop `tasks` table (cascade will handle foreign key)

**Migration Script** (generated by Alembic, manually reviewed):
```python
"""Create tasks table

Revision ID: 003
Revises: 002
Create Date: 2026-02-16

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = '003'
down_revision = '002'
branch_labels = None
depends_on = None

def upgrade():
    op.create_table(
        'tasks',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('user_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('title', sa.String(length=500), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('completed', sa.Boolean(), nullable=False, server_default='false'),
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.text('CURRENT_TIMESTAMP')),
        sa.Column('updated_at', sa.DateTime(), nullable=False, server_default=sa.text('CURRENT_TIMESTAMP')),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
    )
    op.create_index('ix_tasks_user_id', 'tasks', ['user_id'])
    op.create_index('ix_tasks_user_id_id', 'tasks', ['user_id', 'id'])

def downgrade():
    op.drop_index('ix_tasks_user_id_id', table_name='tasks')
    op.drop_index('ix_tasks_user_id', table_name='tasks')
    op.drop_table('tasks')
```

## Query Patterns

### Pattern 1: List All User Tasks
```python
tasks = session.exec(
    select(Task)
    .where(Task.user_id == current_user_id)
    .order_by(Task.created_at.desc())
).all()
```
**Index Used**: `ix_tasks_user_id`

### Pattern 2: Get Single Task
```python
task = session.exec(
    select(Task)
    .where(Task.id == task_id, Task.user_id == current_user_id)
).first()
```
**Index Used**: `ix_tasks_user_id_id` (composite)

### Pattern 3: Create Task
```python
task = Task(
    user_id=current_user_id,
    title="Buy groceries",
    description="Milk, eggs, bread"
)
session.add(task)
session.commit()
session.refresh(task)
```

### Pattern 4: Update Task
```python
task = session.exec(
    select(Task)
    .where(Task.id == task_id, Task.user_id == current_user_id)
).first()
if task:
    task.title = "Updated title"
    task.updated_at = datetime.utcnow()
    session.add(task)
    session.commit()
```

### Pattern 5: Toggle Completion
```python
task = session.exec(
    select(Task)
    .where(Task.id == task_id, Task.user_id == current_user_id)
).first()
if task:
    task.completed = not task.completed
    task.updated_at = datetime.utcnow()
    session.add(task)
    session.commit()
```

### Pattern 6: Delete Task
```python
task = session.exec(
    select(Task)
    .where(Task.id == task_id, Task.user_id == current_user_id)
).first()
if task:
    session.delete(task)
    session.commit()
```

## Data Isolation Strategy

**Principle**: Every query MUST filter by `user_id` to ensure users can only access their own tasks.

**Enforcement Mechanisms**:
1. **Application Layer**: All queries include `where(Task.user_id == current_user_id)`
2. **Authentication Layer**: `get_current_user` dependency extracts user_id from JWT
3. **Code Review**: Checklist item to verify user_id filtering in all queries
4. **Integration Tests**: Verify cross-user access is blocked

**Anti-Pattern** (NEVER DO THIS):
```python
# WRONG - No user_id filter
task = session.exec(select(Task).where(Task.id == task_id)).first()
```

**Correct Pattern**:
```python
# CORRECT - Always filter by user_id
task = session.exec(
    select(Task).where(Task.id == task_id, Task.user_id == current_user_id)
).first()
```

## Performance Considerations

**Expected Load**:
- 100+ concurrent users
- 1000+ tasks per user
- <500ms response time requirement

**Optimization Strategies**:
1. **Indexes**: Composite and single indexes on user_id optimize all queries
2. **Connection Pooling**: SQLModel/SQLAlchemy manages connection pool
3. **Query Efficiency**: All queries use indexed columns (user_id, id)
4. **Neon Serverless**: Automatically scales connections and compute

**Future Enhancements** (if needed):
- Pagination for users with >100 tasks
- Caching layer for frequently accessed tasks
- Read replicas for query scaling

## Schema Evolution

**Extensibility Considerations**:
- `description` field is TEXT type - supports future rich text or markdown
- `completed` boolean can evolve to status enum (todo, in_progress, done, archived)
- Additional fields can be added without breaking existing queries
- Indexes can be added/removed without data migration

**Potential Future Fields**:
- `priority` (INTEGER) - Task prioritization
- `due_date` (TIMESTAMP) - Deadline tracking
- `tags` (ARRAY or JSONB) - Categorization
- `parent_task_id` (UUID) - Subtask support

## Summary

The Task entity provides a simple, extensible foundation for user task management with:
- ✅ Strong data isolation through user_id foreign key and query filtering
- ✅ Optimized query performance through strategic indexing
- ✅ Data integrity through constraints and foreign keys
- ✅ Audit trail through timestamps
- ✅ Type safety through SQLModel
- ✅ Future extensibility through flexible schema design
