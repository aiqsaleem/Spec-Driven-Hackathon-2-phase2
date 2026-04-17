from fastapi import APIRouter, HTTPException, status, Depends
from sqlmodel import Session
from pydantic import BaseModel
from uuid import UUID
from typing import List
from datetime import datetime

from src.core.database import get_session
from src.auth.dependencies import get_current_user
from src.core.notification_service import NotificationService


router = APIRouter(prefix="/api/notifications", tags=["Notifications"])


class NotificationResponse(BaseModel):
    """Response schema for notification"""
    id: str
    task_id: str | None
    type: str
    title: str
    message: str
    is_read: bool
    read_at: str | None
    created_at: str
    metadata: dict


class UnreadCountResponse(BaseModel):
    """Response schema for unread count"""
    unread_count: int


@router.get(
    "",
    response_model=List[NotificationResponse],
    summary="Get user notifications"
)
def get_notifications(
    unread_only: bool = False,
    limit: int = 50,
    current_user_id: UUID = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """
    Retrieve notifications for the authenticated user.

    Query parameters:
    - unread_only: If true, only return unread notifications
    - limit: Maximum number of notifications to return (default 50)
    """
    try:
        notifications = NotificationService.get_user_notifications(
            session=session,
            user_id=current_user_id,
            unread_only=unread_only,
            limit=limit
        )

        return [
            NotificationResponse(
                id=str(notif.id),
                task_id=str(notif.task_id) if notif.task_id else None,
                type=notif.type,
                title=notif.title,
                message=notif.message,
                is_read=notif.is_read,
                read_at=notif.read_at.isoformat() if notif.read_at else None,
                created_at=notif.created_at.isoformat(),
                metadata=notif.notification_metadata
            )
            for notif in notifications
        ]

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve notifications: {str(e)}"
        )


@router.get(
    "/unread-count",
    response_model=UnreadCountResponse,
    summary="Get unread notification count"
)
def get_unread_count(
    current_user_id: UUID = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """
    Get the count of unread notifications for the authenticated user.
    """
    try:
        count = NotificationService.get_unread_count(
            session=session,
            user_id=current_user_id
        )

        return UnreadCountResponse(unread_count=count)

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get unread count: {str(e)}"
        )


@router.post(
    "/{notification_id}/read",
    summary="Mark notification as read"
)
def mark_notification_read(
    notification_id: UUID,
    current_user_id: UUID = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """
    Mark a specific notification as read.
    """
    try:
        success = NotificationService.mark_as_read(
            session=session,
            notification_id=notification_id,
            user_id=current_user_id
        )

        if not success:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Notification not found"
            )

        return {"message": "Notification marked as read"}

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to mark notification as read: {str(e)}"
        )


@router.post(
    "/read-all",
    summary="Mark all notifications as read"
)
def mark_all_notifications_read(
    current_user_id: UUID = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """
    Mark all notifications as read for the authenticated user.
    """
    try:
        count = NotificationService.mark_all_as_read(
            session=session,
            user_id=current_user_id
        )

        return {"message": f"Marked {count} notifications as read"}

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to mark all notifications as read: {str(e)}"
        )


@router.post(
    "/check",
    summary="Manually trigger notification check"
)
def trigger_notification_check(
    current_user_id: UUID = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """
    Manually trigger a check for tasks due soon and create notifications.

    This endpoint is useful for testing or forcing an immediate check.
    In production, this runs automatically via a background scheduler.
    """
    try:
        count = NotificationService.check_and_create_notifications(session)

        return {"message": f"Created {count} new notifications"}

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to check notifications: {str(e)}"
        )
