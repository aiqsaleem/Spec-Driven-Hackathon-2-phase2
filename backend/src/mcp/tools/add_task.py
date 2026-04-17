from fastmcp import Context
from sqlmodel import Session
from uuid import UUID
from datetime import datetime
from typing import Optional

from src.mcp.server import mcp
from src.models.task import Task
from src.core.database import get_session


@mcp.tool()
async def add_task(
    title: str,
    description: Optional[str] = None,
    category: str = "personal",
    priority: str = "medium",
    due_date: Optional[str] = None,
    ctx: Context = None
) -> dict:
    """
    Create a new task for the authenticated user.

    Args:
        title: Task title (required, 1-500 chars)
        description: Task description (optional, max 5000 chars)
        category: Task category (work, personal, health, learning)
        priority: Task priority (high, medium, low)
        due_date: Due date in ISO 8601 format (optional)

    Returns:
        Dict with task details or error
    """
    try:
        # Get user_id from context (injected from JWT token)
        # For now, we'll need to pass this through the agent execution context
        # This is a simplified version - full MCP integration would use TokenClaim

        # Validate category and priority
        valid_categories = ["work", "personal", "health", "learning"]
        valid_priorities = ["high", "medium", "low"]

        if category not in valid_categories:
            return {
                "error": f"Invalid category. Must be one of: {', '.join(valid_categories)}",
                "isError": True
            }

        if priority not in valid_priorities:
            return {
                "error": f"Invalid priority. Must be one of: {', '.join(valid_priorities)}",
                "isError": True
            }

        # Parse due_date if provided
        parsed_due_date = None
        if due_date:
            try:
                parsed_due_date = datetime.fromisoformat(due_date.replace('Z', '+00:00'))
            except ValueError:
                return {
                    "error": "Invalid due_date format. Use ISO 8601 format (e.g., 2026-04-20T10:00:00Z)",
                    "isError": True
                }

        # Get user_id from context metadata
        user_id = ctx.request_context.get("user_id") if ctx and ctx.request_context else None
        if not user_id:
            return {
                "error": "User authentication required",
                "isError": True
            }

        # Create task in database
        session = next(get_session())
        try:
            new_task = Task(
                user_id=UUID(user_id),
                title=title,
                description=description,
                category=category,
                priority=priority,
                due_date=parsed_due_date,
                completed=False
            )

            session.add(new_task)
            session.commit()
            session.refresh(new_task)

            return {
                "id": str(new_task.id),
                "title": new_task.title,
                "description": new_task.description,
                "category": new_task.category,
                "priority": new_task.priority,
                "due_date": new_task.due_date.isoformat() if new_task.due_date else None,
                "completed": new_task.completed,
                "message": f"Task '{title}' created successfully"
            }
        finally:
            session.close()

    except Exception as e:
        return {
            "error": f"Failed to create task: {str(e)}",
            "isError": True
        }
