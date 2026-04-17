from sqlmodel import Field, SQLModel, Relationship, Column, CheckConstraint
from sqlalchemy.dialects.postgresql import JSONB
from datetime import datetime
from uuid import UUID, uuid4
from typing import Optional, TYPE_CHECKING

if TYPE_CHECKING:
    from src.models.message import Message


class ToolCall(SQLModel, table=True):
    """
    Logs MCP tool invocations for debugging, audit, and UI display.

    Tracks tool execution status, timing, and results for transparency
    and troubleshooting.
    """
    __tablename__ = "tool_calls"

    id: UUID = Field(default_factory=uuid4, primary_key=True)
    message_id: UUID = Field(foreign_key="messages.id", index=True, nullable=False)
    tool_name: str = Field(max_length=100, nullable=False)
    tool_input: dict = Field(sa_column=Column(JSONB, nullable=False))
    tool_output: Optional[dict] = Field(default=None, sa_column=Column(JSONB))

    status: str = Field(default="pending", max_length=20, nullable=False)
    execution_time_ms: Optional[int] = Field(default=None)
    error_message: Optional[str] = Field(default=None)
    call_sequence: int = Field(nullable=False)

    created_at: datetime = Field(default_factory=datetime.utcnow, nullable=False)
    completed_at: Optional[datetime] = Field(default=None)

    # Relationships
    message: "Message" = Relationship(back_populates="tool_calls")

    __table_args__ = (
        CheckConstraint("status IN ('pending', 'running', 'completed', 'failed')", name="check_tool_call_status"),
    )
