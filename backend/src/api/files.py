from fastapi import APIRouter, HTTPException, status, Depends, UploadFile, File
from fastapi.responses import FileResponse
from sqlmodel import Session, select
from sqlalchemy.exc import SQLAlchemyError
from uuid import UUID
from pathlib import Path
import os
import shutil
from typing import Optional

from src.models.task import Task
from src.core.database import get_session
from src.auth.dependencies import get_current_user

router = APIRouter(prefix="/api/tasks", tags=["Files"])

# File upload configuration
UPLOAD_DIR = Path("uploads/tasks")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB
ALLOWED_EXTENSIONS = {
    '.pdf', '.doc', '.docx', '.txt', '.jpg', '.jpeg', '.png', '.gif',
    '.xlsx', '.xls', '.csv', '.zip', '.rar'
}


def validate_file(file: UploadFile) -> tuple[bool, Optional[str]]:
    """Validate file size and type"""
    # Check file extension
    file_ext = Path(file.filename).suffix.lower()
    if file_ext not in ALLOWED_EXTENSIONS:
        return False, f"File type {file_ext} not allowed. Allowed types: {', '.join(ALLOWED_EXTENSIONS)}"

    return True, None


@router.post(
    "/{task_id}/attachment",
    summary="Upload file attachment to task"
)
async def upload_task_attachment(
    task_id: UUID,
    file: UploadFile = File(...),
    current_user_id: UUID = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """
    Upload a file attachment to a task.

    - Maximum file size: 10MB
    - Allowed types: PDF, DOC, DOCX, TXT, JPG, PNG, GIF, XLSX, XLS, CSV, ZIP, RAR
    - Only one file per task (replaces existing file)
    """
    try:
        # Verify task ownership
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

        # Validate file
        is_valid, error_msg = validate_file(file)
        if not is_valid:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=error_msg
            )

        # Read file content and check size
        file_content = await file.read()
        file_size = len(file_content)

        if file_size > MAX_FILE_SIZE:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"File size exceeds maximum allowed size of {MAX_FILE_SIZE / (1024*1024)}MB"
            )

        # Delete old file if exists
        if task.file_path and os.path.exists(task.file_path):
            os.remove(task.file_path)

        # Generate unique filename
        file_ext = Path(file.filename).suffix
        unique_filename = f"{task_id}{file_ext}"
        file_path = UPLOAD_DIR / unique_filename

        # Save file
        with open(file_path, "wb") as f:
            f.write(file_content)

        # Update task with file metadata
        task.file_name = file.filename
        task.file_path = str(file_path)
        task.file_size = file_size
        task.file_type = file.content_type

        session.add(task)
        session.commit()
        session.refresh(task)

        return {
            "message": "File uploaded successfully",
            "file_name": task.file_name,
            "file_size": task.file_size,
            "file_type": task.file_type,
            "task_id": str(task.id)
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to upload file: {str(e)}"
        )


@router.get(
    "/{task_id}/attachment",
    summary="Download task attachment"
)
def download_task_attachment(
    task_id: UUID,
    current_user_id: UUID = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """
    Download the file attachment from a task.
    """
    try:
        # Verify task ownership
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

        if not task.file_path or not task.file_name:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="No file attached to this task"
            )

        if not os.path.exists(task.file_path):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="File not found on server"
            )

        return FileResponse(
            path=task.file_path,
            filename=task.file_name,
            media_type=task.file_type or 'application/octet-stream'
        )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to download file: {str(e)}"
        )


@router.delete(
    "/{task_id}/attachment",
    summary="Delete task attachment"
)
def delete_task_attachment(
    task_id: UUID,
    current_user_id: UUID = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """
    Delete the file attachment from a task.
    """
    try:
        # Verify task ownership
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

        if not task.file_path:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="No file attached to this task"
            )

        # Delete file from filesystem
        if os.path.exists(task.file_path):
            os.remove(task.file_path)

        # Clear file metadata from task
        task.file_name = None
        task.file_path = None
        task.file_size = None
        task.file_type = None

        session.add(task)
        session.commit()

        return {"message": "File deleted successfully"}

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete file: {str(e)}"
        )
