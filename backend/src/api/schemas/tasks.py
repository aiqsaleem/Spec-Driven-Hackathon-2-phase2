from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from uuid import UUID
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


class TaskBase(BaseModel):
    """Base schema for task data"""
    title: str = Field(..., min_length=1, max_length=500, description="Task title")
    description: Optional[str] = Field(None, max_length=5000, description="Task description")


class TaskCreateRequest(BaseModel):
    """Request schema for creating a new task"""
    title: str = Field(..., min_length=1, max_length=500, description="Task title")
    description: Optional[str] = Field(None, max_length=5000, description="Task description")
    category: TaskCategory = Field(default=TaskCategory.PERSONAL, description="Task category")
    priority: TaskPriority = Field(default=TaskPriority.MEDIUM, description="Task priority")

    class Config:
        json_schema_extra = {
            "example": {
                "title": "Buy groceries",
                "description": "Milk, eggs, bread",
                "category": "personal",
                "priority": "medium"
            }
        }


class TaskUpdateRequest(BaseModel):
    """Request schema for updating a task"""
    title: str = Field(..., min_length=1, max_length=500, description="Updated title")
    description: Optional[str] = Field(None, max_length=5000, description="Updated description")
    completed: bool = Field(..., description="Updated completion status")
    category: TaskCategory = Field(..., description="Updated category")
    priority: TaskPriority = Field(..., description="Updated priority")

    class Config:
        json_schema_extra = {
            "example": {
                "title": "Buy groceries and cook dinner",
                "description": "Get ingredients for pasta",
                "completed": False,
                "category": "personal",
                "priority": "high"
            }
        }


class TaskCompletionRequest(BaseModel):
    """Request schema for toggling task completion"""
    completed: bool = Field(..., description="New completion status")

    class Config:
        json_schema_extra = {
            "example": {
                "completed": True
            }
        }


class TaskResponse(BaseModel):
    """Response schema for task data"""
    id: UUID
    user_id: UUID
    title: str
    description: Optional[str]
    completed: bool
    category: str
    priority: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
        json_schema_extra = {
            "example": {
                "id": "550e8400-e29b-41d4-a716-446655440000",
                "user_id": "123e4567-e89b-12d3-a456-426614174000",
                "title": "Buy groceries",
                "description": "Milk, eggs, bread",
                "completed": False,
                "category": "personal",
                "priority": "medium",
                "created_at": "2026-02-16T10:00:00Z",
                "updated_at": "2026-02-16T10:00:00Z"
            }
        }
