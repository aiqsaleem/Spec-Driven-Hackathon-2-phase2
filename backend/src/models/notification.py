from sqlmodel import SQLModel, Field, Column
from sqlalchemy.dialects.postgresql import UUID as PGUUID, JSONB
from sqlalchemy import Column as SAColumn
from uuid import UUID, uuid4
from datetime import datetime
from typing import Optional


class Notification(SQLModel, table=True):
    """
    Notification model for task reminders and alerts.

    Tracks notifications sent to users about upcoming or overdue tasks.
    """
    __tablename__ = "notifications"

    id: UUID = Field(
        default_factory=uuid4,
        sa_column=SAColumn(PGUUID(as_uuid=True), primary_key=True)
    )

    user_id: UUID = Field(
        sa_column=SAColumn(PGUUID(as_uuid=True), nullable=False, index=True)
    )

    task_id: Optional[UUID] = Field(
        default=None,
        sa_column=SAColumn(PGUUID(as_uuid=True), nullable=True, index=True)
    )

    type: str = Field(
        max_length=50,
        description="Notification type: task_due_soon, task_overdue, task_completed"
    )

    title: str = Field(max_length=200)
    message: str = Field(max_length=1000)

    is_read: bool = Field(default=False)
    read_at: Optional[datetime] = Field(default=None)

    notification_metadata: dict = Field(
        default_factory=dict,
        sa_column=Column(JSONB, name="metadata")
    )

    created_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        json_schema_extra = {
            "example": {
                "type": "task_due_soon",
                "title": "Task Due Tomorrow",
                "message": "Your task 'Complete project proposal' is due tomorrow",
                "is_read": False
            }
        }
