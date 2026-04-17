from sqlmodel import Session, select
from datetime import datetime, timedelta
from uuid import UUID
from typing import List

from src.models.notification import Notification
from src.models.task import Task


class NotificationService:
    """
    Service for managing task notifications.

    Checks for tasks due within 24 hours and creates notifications.
    """

    @staticmethod
    def check_and_create_notifications(session: Session) -> int:
        """
        Check all tasks and create notifications for tasks due within 24 hours.

        Returns:
            Number of notifications created
        """
        now = datetime.utcnow()
        notification_threshold = now + timedelta(hours=24)

        # Find tasks due within 24 hours that are not completed
        upcoming_tasks = session.exec(
            select(Task).where(
                Task.completed == False,
                Task.due_date != None,
                Task.due_date <= notification_threshold,
                Task.due_date > now
            )
        ).all()

        notifications_created = 0

        for task in upcoming_tasks:
            # Check if notification already exists for this task
            existing_notification = session.exec(
                select(Notification).where(
                    Notification.task_id == task.id,
                    Notification.type == "task_due_soon",
                    Notification.created_at >= now - timedelta(hours=12)  # Don't spam - only one per 12 hours
                )
            ).first()

            if not existing_notification:
                # Calculate time remaining
                time_remaining = task.due_date - now
                hours_remaining = int(time_remaining.total_seconds() / 3600)

                if hours_remaining <= 1:
                    time_text = "in less than 1 hour"
                elif hours_remaining < 24:
                    time_text = f"in {hours_remaining} hours"
                else:
                    time_text = "tomorrow"

                # Create notification
                notification = Notification(
                    user_id=task.user_id,
                    task_id=task.id,
                    type="task_due_soon",
                    title=f"⏰ Task Due Soon",
                    message=f"Your task '{task.title}' is due {time_text}",
                    notification_metadata={
                        "task_title": task.title,
                        "task_category": task.category,
                        "task_priority": task.priority,
                        "due_date": task.due_date.isoformat(),
                        "hours_remaining": hours_remaining
                    }
                )
                session.add(notification)
                notifications_created += 1

        # Check for overdue tasks
        overdue_tasks = session.exec(
            select(Task).where(
                Task.completed == False,
                Task.due_date != None,
                Task.due_date < now
            )
        ).all()

        for task in overdue_tasks:
            # Check if notification already exists
            existing_notification = session.exec(
                select(Notification).where(
                    Notification.task_id == task.id,
                    Notification.type == "task_overdue",
                    Notification.created_at >= now - timedelta(hours=24)  # One per day
                )
            ).first()

            if not existing_notification:
                # Calculate how overdue
                time_overdue = now - task.due_date
                days_overdue = int(time_overdue.total_seconds() / 86400)

                if days_overdue == 0:
                    overdue_text = "today"
                elif days_overdue == 1:
                    overdue_text = "yesterday"
                else:
                    overdue_text = f"{days_overdue} days ago"

                notification = Notification(
                    user_id=task.user_id,
                    task_id=task.id,
                    type="task_overdue",
                    title=f"🔴 Task Overdue",
                    message=f"Your task '{task.title}' was due {overdue_text}",
                    notification_metadata={
                        "task_title": task.title,
                        "task_category": task.category,
                        "task_priority": task.priority,
                        "due_date": task.due_date.isoformat(),
                        "days_overdue": days_overdue
                    }
                )
                session.add(notification)
                notifications_created += 1

        session.commit()
        return notifications_created

    @staticmethod
    def get_user_notifications(
        session: Session,
        user_id: UUID,
        unread_only: bool = False,
        limit: int = 50
    ) -> List[Notification]:
        """
        Get notifications for a user.

        Args:
            session: Database session
            user_id: User ID
            unread_only: If True, only return unread notifications
            limit: Maximum number of notifications to return

        Returns:
            List of notifications
        """
        query = select(Notification).where(
            Notification.user_id == user_id
        )

        if unread_only:
            query = query.where(Notification.is_read == False)

        query = query.order_by(Notification.created_at.desc()).limit(limit)

        return list(session.exec(query).all())

    @staticmethod
    def mark_as_read(session: Session, notification_id: UUID, user_id: UUID) -> bool:
        """
        Mark a notification as read.

        Args:
            session: Database session
            notification_id: Notification ID
            user_id: User ID (for security check)

        Returns:
            True if successful, False otherwise
        """
        notification = session.get(Notification, notification_id)

        if not notification or notification.user_id != user_id:
            return False

        notification.is_read = True
        notification.read_at = datetime.utcnow()
        session.add(notification)
        session.commit()

        return True

    @staticmethod
    def mark_all_as_read(session: Session, user_id: UUID) -> int:
        """
        Mark all notifications as read for a user.

        Args:
            session: Database session
            user_id: User ID

        Returns:
            Number of notifications marked as read
        """
        notifications = session.exec(
            select(Notification).where(
                Notification.user_id == user_id,
                Notification.is_read == False
            )
        ).all()

        count = 0
        for notification in notifications:
            notification.is_read = True
            notification.read_at = datetime.utcnow()
            session.add(notification)
            count += 1

        session.commit()
        return count

    @staticmethod
    def get_unread_count(session: Session, user_id: UUID) -> int:
        """
        Get count of unread notifications for a user.

        Args:
            session: Database session
            user_id: User ID

        Returns:
            Count of unread notifications
        """
        from sqlalchemy import func

        result = session.exec(
            select(func.count(Notification.id)).where(
                Notification.user_id == user_id,
                Notification.is_read == False
            )
        ).one()

        return result or 0
