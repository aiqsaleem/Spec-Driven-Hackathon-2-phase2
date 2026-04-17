from sqlmodel import Field, SQLModel, Relationship, Column
from sqlalchemy.dialects.postgresql import JSONB
from datetime import datetime
from uuid import UUID, uuid4
from typing import Optional, List, TYPE_CHECKING

if TYPE_CHECKING:
    from src.models.message import Message


class Conversation(SQLModel, table=True):
    """
    Represents a chat session between a user and the AI agent.

    Conversations are scoped to individual users and persist across
    server restarts to support stateless architecture.
    """
    __tablename__ = "conversations"

    id: UUID = Field(default_factory=uuid4, primary_key=True)
    user_id: UUID = Field(foreign_key="users.id", index=True, nullable=False)
    title: Optional[str] = Field(default=None, max_length=255)
    model: str = Field(max_length=100, nullable=False)
    system_prompt: Optional[str] = Field(default=None)
    conversation_metadata: dict = Field(default_factory=dict, sa_column=Column(JSONB, name="metadata"))

    created_at: datetime = Field(default_factory=datetime.utcnow, nullable=False)
    updated_at: datetime = Field(default_factory=datetime.utcnow, nullable=False)
    archived_at: Optional[datetime] = Field(default=None)

    # Relationships
    messages: List["Message"] = Relationship(
        back_populates="conversation",
        sa_relationship_kwargs={"cascade": "all, delete-orphan", "lazy": "selectin"}
    )
