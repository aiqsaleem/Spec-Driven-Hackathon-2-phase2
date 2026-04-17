from fastapi import APIRouter, HTTPException, status, Depends
from sqlmodel import Session, select, or_, and_
from sqlalchemy.exc import SQLAlchemyError
from typing import List
from uuid import UUID
from datetime import datetime, timedelta

from src.api.schemas.tasks import (
    TaskCreateRequest,
    TaskUpdateRequest,
    TaskCompletionRequest,
    TaskResponse
)
from src.models.task import Task
from src.core.database import get_session
from src.auth.dependencies import get_current_user

router = APIRouter(prefix="/api/tasks", tags=["Tasks"])


@router.get(
    "",
    response_model=List[TaskResponse],
    summary="List all tasks for authenticated user"
)
def get_tasks(
    current_user_id: UUID = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """
    Retrieve all tasks belonging to the authenticated user.
    Tasks are ordered by creation date (newest first).
    Automatically deletes completed tasks older than 24 hours.
    Automatically upgrades tasks to high priority when due within 48 hours.
    """
    try:
        # Delete completed tasks older than 24 hours
        cutoff_time = datetime.utcnow() - timedelta(hours=24)
        old_completed_tasks = session.exec(
            select(Task).where(
                Task.user_id == current_user_id,
                Task.completed == True,
                Task.completed_at != None,
                Task.completed_at < cutoff_time
            )
        ).all()

        for task in old_completed_tasks:
            session.delete(task)

        if old_completed_tasks:
            session.commit()

        # Auto-upgrade tasks due within 48 hours to high priority
        urgent_threshold = datetime.utcnow() + timedelta(hours=48)
        urgent_tasks = session.exec(
            select(Task).where(
                Task.user_id == current_user_id,
                Task.completed == False,
                Task.due_date != None,
                Task.due_date <= urgent_threshold,
                Task.priority != "high"
            )
        ).all()

        for task in urgent_tasks:
            task.priority = "high"
            task.updated_at = datetime.utcnow()
            session.add(task)

        if urgent_tasks:
            session.commit()

        # Build query with user_id filter (CRITICAL for data isolation)
        query = select(Task).where(Task.user_id == current_user_id)

        # Order by creation date (newest first)
        query = query.order_by(Task.created_at.desc())

        tasks = session.exec(query).all()
        return tasks
    except SQLAlchemyError as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )


@router.get(
    "/today-list",
    response_model=List[TaskResponse],
    summary="Get today's priority tasks"
)
def get_today_list(
    current_user_id: UUID = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """
    Retrieve today's priority tasks for the authenticated user.

    Returns tasks that meet ANY of these criteria:
    - High priority tasks (not completed)
    - Tasks due today
    - Tasks due tomorrow

    Tasks are ordered by priority (high first) and then by due date.
    """
    try:
        now = datetime.utcnow()
        today_end = now.replace(hour=23, minute=59, second=59, microsecond=999999)
        tomorrow_end = (now + timedelta(days=1)).replace(hour=23, minute=59, second=59, microsecond=999999)

        # Query for tasks that are:
        # 1. High priority (not completed), OR
        # 2. Due today or tomorrow (not completed)
        query = select(Task).where(
            and_(
                Task.user_id == current_user_id,
                Task.completed == False,
                or_(
                    Task.priority == "high",
                    and_(
                        Task.due_date != None,
                        Task.due_date <= tomorrow_end
                    )
                )
            )
        ).order_by(
            # Order by priority first (high = 1, medium = 2, low = 3)
            Task.priority.desc(),
            # Then by due date (earliest first, nulls last)
            Task.due_date.asc()
        )

        tasks = session.exec(query).all()
        return tasks
    except SQLAlchemyError as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )


@router.post(
    "",
    response_model=TaskResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new task"
)
def create_task(
    task_data: TaskCreateRequest,
    current_user_id: UUID = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """
    Create a new task for the authenticated user.

    - **title**: Task title (required, 1-500 chars)
    - **description**: Task description (optional, max 5000 chars)
    - **category**: Task category (work, personal, health, learning)
    - **priority**: Task priority (high, medium, low)
    """
    try:
        # Create task associated with authenticated user
        new_task = Task(
            user_id=current_user_id,
            title=task_data.title,
            description=task_data.description,
            category=task_data.category.value,
            priority=task_data.priority.value,
            due_date=task_data.due_date,
            completed=False
        )

        session.add(new_task)
        session.commit()
        session.refresh(new_task)

        # Ensure response includes all fields including ID
        return TaskResponse.model_validate(new_task)
    except SQLAlchemyError as e:
        session.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )


@router.get(
    "/{task_id}",
    response_model=TaskResponse,
    summary="Get a specific task"
)
def get_task(
    task_id: UUID,
    current_user_id: UUID = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """
    Retrieve a single task by ID.

    Task must belong to the authenticated user.
    """
    try:
        # Query with user_id filter for ownership verification
        task = session.exec(
            select(Task).where(
                Task.id == task_id,
                Task.user_id == current_user_id
            )
        ).first()

        if not task:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Task not found"
            )

        return task
    except HTTPException:
        raise
    except SQLAlchemyError as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )


@router.put(
    "/{task_id}",
    response_model=TaskResponse,
    summary="Update a task"
)
def update_task(
    task_id: UUID,
    task_data: TaskUpdateRequest,
    current_user_id: UUID = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """
    Update an existing task (full replacement).

    Task must belong to the authenticated user.
    Completed tasks cannot be edited.
    """
    try:
        # Query with user_id filter for ownership verification
        task = session.exec(
            select(Task).where(
                Task.id == task_id,
                Task.user_id == current_user_id
            )
        ).first()

        if not task:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Task not found"
            )

        # Prevent editing completed tasks
        if task.completed:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Cannot edit completed tasks"
            )

        # Update all fields
        task.title = task_data.title
        task.description = task_data.description
        task.completed = task_data.completed
        task.category = task_data.category.value
        task.priority = task_data.priority.value
        task.due_date = task_data.due_date

        # Update timestamp
        task.updated_at = datetime.utcnow()

        session.add(task)
        session.commit()
        session.refresh(task)

        return task
    except HTTPException:
        raise
    except SQLAlchemyError as e:
        session.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )


@router.patch(
    "/{task_id}/complete",
    response_model=TaskResponse,
    summary="Toggle task completion status"
)
def toggle_task_completion(
    task_id: UUID,
    completion_data: TaskCompletionRequest,
    current_user_id: UUID = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """
    Toggle the completion status of a task.

    Task must belong to the authenticated user.
    Sets completed_at timestamp when marking as complete.
    """
    try:
        # Query with user_id filter for ownership verification
        task = session.exec(
            select(Task).where(
                Task.id == task_id,
                Task.user_id == current_user_id
            )
        ).first()

        if not task:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Task not found"
            )

        # Update completion status
        task.completed = completion_data.completed

        # Store original priority before update
        was_high_priority = task.priority == "high"

        # Set completed_at timestamp when marking as complete
        if completion_data.completed:
            task.completed_at = datetime.utcnow()
        else:
            task.completed_at = None

        # Update timestamp
        task.updated_at = datetime.utcnow()

        session.add(task)
        session.commit()
        session.refresh(task)

        # If a high priority task was completed, promote the next most urgent task
        if completion_data.completed and was_high_priority:
            # Find the next most urgent incomplete task (by due date)
            next_urgent_task = session.exec(
                select(Task).where(
                    Task.user_id == current_user_id,
                    Task.completed == False,
                    Task.due_date != None,
                    Task.priority != "high"
                ).order_by(Task.due_date.asc())
            ).first()

            if next_urgent_task:
                next_urgent_task.priority = "high"
                next_urgent_task.updated_at = datetime.utcnow()
                session.add(next_urgent_task)
                session.commit()

        return task
    except HTTPException:
        raise
    except SQLAlchemyError as e:
        session.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )


@router.delete(
    "/{task_id}",
    summary="Delete a task"
)
def delete_task(
    task_id: UUID,
    current_user_id: UUID = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """
    Delete an existing task permanently.

    Task must belong to the authenticated user.
    Completed tasks cannot be deleted.
    """
    try:
        # Query with user_id filter for ownership verification
        task = session.exec(
            select(Task).where(
                Task.id == task_id,
                Task.user_id == current_user_id
            )
        ).first()

        if not task:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Task not found"
            )

        # Prevent deleting completed tasks
        if task.completed:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Cannot delete completed tasks"
            )

        session.delete(task)
        session.commit()

        return {"message": "Task deleted successfully"}
    except HTTPException:
        raise
    except SQLAlchemyError as e:
        session.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )
