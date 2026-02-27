from sqlmodel import SQLModel, Field, Index
from datetime import datetime
from uuid import UUID, uuid4
from typing import Optional
from enum import Enum


class TaskCategory(str, Enum):
    """Task category options"""
    WORK = "work"
    PERSONAL = "personal"
    HEALTH = "health"
    LEARNING = "learning"


class TaskPriority(str, Enum):
    """Task priority levels"""
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class Task(SQLModel, table=True):
    """Task model representing a user's work item"""
    __tablename__ = "tasks"

    id: UUID = Field(default_factory=uuid4, primary_key=True)
    user_id: UUID = Field(foreign_key="users.id", index=True, nullable=False)
    title: str = Field(max_length=500, nullable=False)
    description: Optional[str] = Field(default=None, max_length=5000)
    completed: bool = Field(default=False, nullable=False)
    category: str = Field(default=TaskCategory.PERSONAL.value, nullable=False)
    priority: str = Field(default=TaskPriority.MEDIUM.value, nullable=False)
    created_at: datetime = Field(default_factory=datetime.utcnow, nullable=False)
    updated_at: datetime = Field(default_factory=datetime.utcnow, nullable=False)

    __table_args__ = (
        Index('ix_tasks_user_id', 'user_id'),
        Index('ix_tasks_user_id_id', 'user_id', 'id'),
    )
