from sqlmodel import Field, SQLModel, Relationship, Column, CheckConstraint
from sqlalchemy.dialects.postgresql import JSONB
from datetime import datetime
from uuid import UUID, uuid4
from typing import Optional, List, TYPE_CHECKING

if TYPE_CHECKING:
    from src.models.conversation import Conversation
    from src.models.tool_call import ToolCall


class Message(SQLModel, table=True):
    """
    Represents a single message in a conversation (user, assistant, or system).

    Messages are ordered by sequence_number within each conversation
    and support tool call tracking for agent transparency.
    """
    __tablename__ = "messages"

    id: UUID = Field(default_factory=uuid4, primary_key=True)
    conversation_id: UUID = Field(foreign_key="conversations.id", index=True, nullable=False)
    role: str = Field(max_length=20, nullable=False)
    content: str = Field(nullable=False)

    token_count: Optional[int] = Field(default=None)
    sequence_number: int = Field(nullable=False)
    has_tool_calls: bool = Field(default=False)

    message_metadata: dict = Field(default_factory=dict, sa_column=Column(JSONB, name="metadata"))
    created_at: datetime = Field(default_factory=datetime.utcnow, nullable=False)

    # Relationships
    conversation: "Conversation" = Relationship(back_populates="messages")
    tool_calls: List["ToolCall"] = Relationship(
        back_populates="message",
        sa_relationship_kwargs={"cascade": "all, delete-orphan"}
    )

    __table_args__ = (
        CheckConstraint("role IN ('user', 'assistant', 'system')", name="check_message_role"),
    )
