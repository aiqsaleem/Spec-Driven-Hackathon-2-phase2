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
    due_date: Optional[datetime] = Field(None, description="Task due date")

    class Config:
        json_schema_extra = {
            "example": {
                "title": "Buy groceries",
                "description": "Milk, eggs, bread",
                "category": "personal",
                "priority": "medium",
                "due_date": "2026-04-20T10:00:00Z"
            }
        }


class TaskUpdateRequest(BaseModel):
    """Request schema for updating a task"""
    title: str = Field(..., min_length=1, max_length=500, description="Updated title")
    description: Optional[str] = Field(None, max_length=5000, description="Updated description")
    completed: bool = Field(..., description="Updated completion status")
    category: TaskCategory = Field(..., description="Updated category")
    priority: TaskPriority = Field(..., description="Updated priority")
    due_date: Optional[datetime] = Field(None, description="Updated due date")

    class Config:
        json_schema_extra = {
            "example": {
                "title": "Buy groceries and cook dinner",
                "description": "Get ingredients for pasta",
                "completed": False,
                "category": "personal",
                "priority": "high",
                "due_date": "2026-04-20T18:00:00Z"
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
    user_id: UUID = Field(..., alias="userId")
    title: str
    description: Optional[str]
    completed: bool
    completed_at: Optional[datetime] = Field(None, alias="completedAt")
    due_date: Optional[datetime] = Field(None, alias="dueDate")
    category: str
    priority: str
    file_name: Optional[str] = Field(None, alias="fileName")
    file_path: Optional[str] = Field(None, alias="filePath")
    file_size: Optional[int] = Field(None, alias="fileSize")
    file_type: Optional[str] = Field(None, alias="fileType")
    created_at: datetime = Field(..., alias="createdAt")
    updated_at: datetime = Field(..., alias="updatedAt")

    class Config:
        from_attributes = True
        populate_by_name = True
        json_schema_extra = {
            "example": {
                "id": "550e8400-e29b-41d4-a716-446655440000",
                "userId": "123e4567-e89b-12d3-a456-426614174000",
                "title": "Buy groceries",
                "description": "Milk, eggs, bread",
                "completed": False,
                "completedAt": None,
                "dueDate": "2026-04-20T10:00:00Z",
                "category": "personal",
                "priority": "medium",
                "fileName": "shopping-list.pdf",
                "filePath": "/uploads/tasks/550e8400.pdf",
                "fileSize": 102400,
                "fileType": "application/pdf",
                "createdAt": "2026-02-16T10:00:00Z",
                "updatedAt": "2026-02-16T10:00:00Z"
            }
        }
