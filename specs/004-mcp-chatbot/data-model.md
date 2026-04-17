# Data Model: AI Chatbot with MCP Agent Architecture

**Feature**: 004-mcp-chatbot
**Date**: 2026-02-27
**Purpose**: Define database schema and entity relationships for stateless conversation management

## Entity Relationship Diagram

```
User (existing)
  ↓ 1:N
Conversation
  ↓ 1:N
Message
  ↓ 1:N
ToolCall
```

## Entities

### 1. Conversation

**Purpose**: Represents a chat session between a user and the AI agent

**Attributes**:
- `id`: UUID, Primary Key
- `user_id`: UUID, Foreign Key → users.id, NOT NULL, Indexed
- `title`: VARCHAR(255), Optional (auto-generated from first message)
- `model`: VARCHAR(100), NOT NULL (e.g., "gpt-4.1")
- `system_prompt`: TEXT, Optional (custom instructions)
- `metadata`: JSONB, Default {} (UI state, tags, etc.)
- `created_at`: TIMESTAMP WITH TIME ZONE, Default NOW()
- `updated_at`: TIMESTAMP WITH TIME ZONE, Default NOW()
- `archived_at`: TIMESTAMP WITH TIME ZONE, Nullable

**Relationships**:
- Belongs to: User (user_id)
- Has many: Messages (conversation_id)

**Constraints**:
- Foreign key: user_id REFERENCES users(id) ON DELETE CASCADE
- Index: (user_id, updated_at DESC) for conversation list queries
- Index: (user_id, created_at DESC) for chronological ordering

**Validation Rules**:
- user_id must exist in users table
- model must be non-empty string
- title max length 255 characters
- archived_at must be >= created_at if set

**State Transitions**:
- Created → Active (first message added)
- Active → Archived (user archives conversation)
- Archived → Active (user restores conversation)

### 2. Message

**Purpose**: Represents a single message in a conversation (user, assistant, or system)

**Attributes**:
- `id`: UUID, Primary Key
- `conversation_id`: UUID, Foreign Key → conversations.id, NOT NULL, Indexed
- `role`: VARCHAR(20), NOT NULL, CHECK IN ('user', 'assistant', 'system')
- `content`: TEXT, NOT NULL
- `token_count`: INTEGER, Nullable (calculated for context window management)
- `sequence_number`: INTEGER, NOT NULL (ordering within conversation)
- `has_tool_calls`: BOOLEAN, Default FALSE
- `metadata`: JSONB, Default {} (model version, temperature, etc.)
- `created_at`: TIMESTAMP WITH TIME ZONE, Default NOW()

**Relationships**:
- Belongs to: Conversation (conversation_id)
- Has many: ToolCalls (message_id)

**Constraints**:
- Foreign key: conversation_id REFERENCES conversations(id) ON DELETE CASCADE
- Unique: (conversation_id, sequence_number)
- Index: (conversation_id, sequence_number ASC) for history retrieval
- Index: (created_at DESC) for recent messages
- Check: role IN ('user', 'assistant', 'system')
- Check: content length > 0

**Validation Rules**:
- conversation_id must exist in conversations table
- role must be one of: user, assistant, system
- content must not be empty
- sequence_number must be unique within conversation
- sequence_number must be positive integer
- token_count must be positive if set

**Ordering**:
- Messages ordered by sequence_number within conversation
- Sequence numbers assigned atomically to prevent race conditions

### 3. ToolCall

**Purpose**: Logs MCP tool invocations for debugging, audit, and UI display

**Attributes**:
- `id`: UUID, Primary Key
- `message_id`: UUID, Foreign Key → messages.id, NOT NULL, Indexed
- `tool_name`: VARCHAR(100), NOT NULL
- `tool_input`: JSONB, NOT NULL (tool arguments)
- `tool_output`: JSONB, Nullable (tool result)
- `status`: VARCHAR(20), Default 'pending', CHECK IN ('pending', 'running', 'completed', 'failed')
- `execution_time_ms`: INTEGER, Nullable (performance tracking)
- `error_message`: TEXT, Nullable (if status = 'failed')
- `call_sequence`: INTEGER, NOT NULL (ordering within message)
- `created_at`: TIMESTAMP WITH TIME ZONE, Default NOW()
- `completed_at`: TIMESTAMP WITH TIME ZONE, Nullable

**Relationships**:
- Belongs to: Message (message_id)

**Constraints**:
- Foreign key: message_id REFERENCES messages(id) ON DELETE CASCADE
- Index: (message_id, call_sequence ASC) for tool call ordering
- Index: (tool_name) for analytics
- Index: (status) for monitoring pending/failed calls
- Check: status IN ('pending', 'running', 'completed', 'failed')
- Check: execution_time_ms >= 0 if set

**Validation Rules**:
- message_id must exist in messages table
- tool_name must be non-empty
- tool_input must be valid JSON object
- tool_output must be valid JSON if set
- status must be one of: pending, running, completed, failed
- execution_time_ms must be non-negative if set
- error_message required if status = 'failed'
- completed_at required if status IN ('completed', 'failed')
- call_sequence must be unique within message

**State Transitions**:
- pending → running (tool execution starts)
- running → completed (tool succeeds)
- running → failed (tool errors)

## SQLModel Implementations

### Conversation Model

```python
from sqlmodel import Field, SQLModel, Relationship, Column
from sqlalchemy.dialects.postgresql import JSONB
from datetime import datetime
from uuid import UUID, uuid4
from typing import Optional, List

class Conversation(SQLModel, table=True):
    __tablename__ = "conversations"

    id: UUID = Field(default_factory=uuid4, primary_key=True)
    user_id: UUID = Field(foreign_key="users.id", index=True, nullable=False)
    title: Optional[str] = Field(default=None, max_length=255)
    model: str = Field(max_length=100, nullable=False)
    system_prompt: Optional[str] = Field(default=None)
    metadata: dict = Field(default_factory=dict, sa_column=Column(JSONB))

    created_at: datetime = Field(default_factory=datetime.utcnow, nullable=False)
    updated_at: datetime = Field(default_factory=datetime.utcnow, nullable=False)
    archived_at: Optional[datetime] = Field(default=None)

    # Relationships
    messages: List["Message"] = Relationship(
        back_populates="conversation",
        sa_relationship_kwargs={"cascade": "all, delete-orphan", "lazy": "selectin"}
    )
```

### Message Model

```python
from sqlmodel import Field, SQLModel, Relationship, Column, CheckConstraint
from sqlalchemy.dialects.postgresql import JSONB
from datetime import datetime
from uuid import UUID, uuid4
from typing import Optional, List

class Message(SQLModel, table=True):
    __tablename__ = "messages"

    id: UUID = Field(default_factory=uuid4, primary_key=True)
    conversation_id: UUID = Field(foreign_key="conversations.id", index=True, nullable=False)
    role: str = Field(max_length=20, nullable=False)
    content: str = Field(nullable=False)

    token_count: Optional[int] = Field(default=None)
    sequence_number: int = Field(nullable=False)
    has_tool_calls: bool = Field(default=False)

    metadata: dict = Field(default_factory=dict, sa_column=Column(JSONB))
    created_at: datetime = Field(default_factory=datetime.utcnow, nullable=False)

    # Relationships
    conversation: Conversation = Relationship(back_populates="messages")
    tool_calls: List["ToolCall"] = Relationship(
        back_populates="message",
        sa_relationship_kwargs={"cascade": "all, delete-orphan"}
    )

    __table_args__ = (
        CheckConstraint("role IN ('user', 'assistant', 'system')", name="check_message_role"),
    )
```

### ToolCall Model

```python
from sqlmodel import Field, SQLModel, Relationship, Column, CheckConstraint
from sqlalchemy.dialects.postgresql import JSONB
from datetime import datetime
from uuid import UUID, uuid4
from typing import Optional

class ToolCall(SQLModel, table=True):
    __tablename__ = "tool_calls"

    id: UUID = Field(default_factory=uuid4, primary_key=True)
    message_id: UUID = Field(foreign_key="messages.id", index=True, nullable=False)
    tool_name: str = Field(max_length=100, nullable=False)
    tool_input: dict = Field(sa_column=Column(JSONB), nullable=False)
    tool_output: Optional[dict] = Field(default=None, sa_column=Column(JSONB))

    status: str = Field(default="pending", max_length=20, nullable=False)
    execution_time_ms: Optional[int] = Field(default=None)
    error_message: Optional[str] = Field(default=None)
    call_sequence: int = Field(nullable=False)

    created_at: datetime = Field(default_factory=datetime.utcnow, nullable=False)
    completed_at: Optional[datetime] = Field(default=None)

    # Relationships
    message: Message = Relationship(back_populates="tool_calls")

    __table_args__ = (
        CheckConstraint("status IN ('pending', 'running', 'completed', 'failed')", name="check_tool_call_status"),
    )
```

## Database Migration

### Alembic Migration Script

```python
# backend/alembic/versions/006_add_conversation_message_tables.py
"""Add conversation and message tables for chatbot

Revision ID: 006
Revises: 005
Create Date: 2026-02-27
"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql
import sqlmodel

revision = '006'
down_revision = '005'
branch_labels = None
depends_on = None

def upgrade() -> None:
    # Create conversations table
    op.create_table(
        'conversations',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('user_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('title', sa.String(255), nullable=True),
        sa.Column('model', sa.String(100), nullable=False),
        sa.Column('system_prompt', sa.Text(), nullable=True),
        sa.Column('metadata', postgresql.JSONB(), nullable=False, server_default='{}'),
        sa.Column('created_at', sa.TIMESTAMP(timezone=True), nullable=False, server_default=sa.text('NOW()')),
        sa.Column('updated_at', sa.TIMESTAMP(timezone=True), nullable=False, server_default=sa.text('NOW()')),
        sa.Column('archived_at', sa.TIMESTAMP(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
    )
    op.create_index('idx_conversations_user_id', 'conversations', ['user_id'])
    op.create_index('idx_conversations_user_updated', 'conversations', ['user_id', 'updated_at'])

    # Create messages table
    op.create_table(
        'messages',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('conversation_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('role', sa.String(20), nullable=False),
        sa.Column('content', sa.Text(), nullable=False),
        sa.Column('token_count', sa.Integer(), nullable=True),
        sa.Column('sequence_number', sa.Integer(), nullable=False),
        sa.Column('has_tool_calls', sa.Boolean(), nullable=False, server_default='false'),
        sa.Column('metadata', postgresql.JSONB(), nullable=False, server_default='{}'),
        sa.Column('created_at', sa.TIMESTAMP(timezone=True), nullable=False, server_default=sa.text('NOW()')),
        sa.ForeignKeyConstraint(['conversation_id'], ['conversations.id'], ondelete='CASCADE'),
        sa.CheckConstraint("role IN ('user', 'assistant', 'system')", name='check_message_role'),
        sa.UniqueConstraint('conversation_id', 'sequence_number', name='uq_message_conversation_sequence'),
    )
    op.create_index('idx_messages_conversation_seq', 'messages', ['conversation_id', 'sequence_number'])
    op.create_index('idx_messages_created_at', 'messages', ['created_at'])

    # Create tool_calls table
    op.create_table(
        'tool_calls',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('message_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('tool_name', sa.String(100), nullable=False),
        sa.Column('tool_input', postgresql.JSONB(), nullable=False),
        sa.Column('tool_output', postgresql.JSONB(), nullable=True),
        sa.Column('status', sa.String(20), nullable=False, server_default='pending'),
        sa.Column('execution_time_ms', sa.Integer(), nullable=True),
        sa.Column('error_message', sa.Text(), nullable=True),
        sa.Column('call_sequence', sa.Integer(), nullable=False),
        sa.Column('created_at', sa.TIMESTAMP(timezone=True), nullable=False, server_default=sa.text('NOW()')),
        sa.Column('completed_at', sa.TIMESTAMP(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(['message_id'], ['messages.id'], ondelete='CASCADE'),
        sa.CheckConstraint("status IN ('pending', 'running', 'completed', 'failed')", name='check_tool_call_status'),
    )
    op.create_index('idx_tool_calls_message_seq', 'tool_calls', ['message_id', 'call_sequence'])
    op.create_index('idx_tool_calls_tool_name', 'tool_calls', ['tool_name'])
    op.create_index('idx_tool_calls_status', 'tool_calls', ['status'])

def downgrade() -> None:
    op.drop_table('tool_calls')
    op.drop_table('messages')
    op.drop_table('conversations')
```

## Query Patterns

### Get Conversation History (Token-Based Window)

```python
from sqlmodel import Session, select, func

def get_conversation_history(
    session: Session,
    conversation_id: UUID,
    max_tokens: int = 100000
) -> List[Message]:
    """Retrieve messages that fit within token budget."""
    # Get messages in reverse order
    query = (
        select(Message)
        .where(Message.conversation_id == conversation_id)
        .order_by(Message.sequence_number.desc())
    )

    messages = session.exec(query).all()

    # Calculate cumulative tokens
    selected_messages = []
    cumulative_tokens = 0

    for message in messages:
        message_tokens = message.token_count or len(message.content) // 4

        if cumulative_tokens + message_tokens > max_tokens:
            break

        selected_messages.append(message)
        cumulative_tokens += message_tokens

    # Return in chronological order
    return list(reversed(selected_messages))
```

### Get Next Sequence Number (Atomic)

```python
def get_next_sequence_number(
    session: Session,
    conversation_id: UUID
) -> int:
    """Get next sequence number atomically."""
    result = session.exec(
        select(func.max(Message.sequence_number))
        .where(Message.conversation_id == conversation_id)
        .with_for_update()  # Row-level lock
    ).one()

    return (result or 0) + 1
```

## Performance Considerations

### Indexes

- **conversations(user_id, updated_at DESC)**: Fast conversation list queries
- **messages(conversation_id, sequence_number)**: Efficient history retrieval
- **tool_calls(message_id, call_sequence)**: Quick tool call reconstruction
- **tool_calls(tool_name)**: Analytics and monitoring
- **tool_calls(status)**: Find pending/failed calls

### Partitioning (Future Enhancement)

For high-volume deployments, consider partitioning messages table by created_at (monthly partitions).

## Data Integrity

### Foreign Key Cascades

- Deleting a user → cascades to conversations → cascades to messages → cascades to tool_calls
- Deleting a conversation → cascades to messages → cascades to tool_calls
- Deleting a message → cascades to tool_calls

### Constraints

- Unique constraint on (conversation_id, sequence_number) prevents duplicate sequence numbers
- Check constraints enforce valid role and status values
- NOT NULL constraints ensure required fields are always present

## Summary

This data model provides:
- **User Isolation**: All conversations scoped to user_id
- **Stateless Design**: Complete conversation history in database
- **Tool Transparency**: Full audit trail of tool invocations
- **Performance**: Optimized indexes for common query patterns
- **Integrity**: Foreign key cascades and constraints enforce data consistency
- **Scalability**: Token-based context window management prevents unbounded growth
