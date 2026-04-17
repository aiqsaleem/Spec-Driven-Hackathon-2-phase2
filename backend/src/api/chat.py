from fastapi import APIRouter, HTTPException, status, Depends, UploadFile, File
from sqlmodel import Session, select
from pydantic import BaseModel, Field
from uuid import UUID
from typing import Optional, List
from datetime import datetime

from src.core.database import get_session
from src.auth.dependencies import get_current_user
from src.agent.orchestrator import AgentOrchestrator
from src.models.conversation import Conversation
from src.models.message import Message
from src.core.document_processor import DocumentProcessor


router = APIRouter(prefix="/api/chat", tags=["Chat"])
orchestrator = AgentOrchestrator()


class ChatRequest(BaseModel):
    """Request schema for sending a chat message"""
    message: str = Field(..., min_length=1, max_length=5000)
    conversation_id: Optional[str] = Field(default=None)


class ChatResponse(BaseModel):
    """Response schema for chat messages"""
    conversation_id: str
    message: str
    tool_calls: List[dict]
    message_id: str


class ConversationResponse(BaseModel):
    """Response schema for conversation metadata"""
    id: str
    title: str
    created_at: str
    updated_at: str


class MessageResponse(BaseModel):
    """Response schema for message history"""
    id: str
    role: str
    content: str
    has_tool_calls: bool
    created_at: str


@router.post(
    "/messages",
    response_model=ChatResponse,
    summary="Send a chat message"
)
async def send_message(
    request: ChatRequest,
    current_user_id: UUID = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """
    Send a message to the AI chatbot and get a response.

    Creates a new conversation if conversation_id is not provided.
    Executes agent with conversation history and tool calling support.
    """
    try:
        conversation_id = None

        # Get or create conversation
        if request.conversation_id:
            try:
                # Verify conversation exists and belongs to user
                conversation = session.get(Conversation, UUID(request.conversation_id))
                if not conversation:
                    raise HTTPException(
                        status_code=status.HTTP_404_NOT_FOUND,
                        detail="Conversation not found"
                    )
                if conversation.user_id != current_user_id:
                    raise HTTPException(
                        status_code=status.HTTP_403_FORBIDDEN,
                        detail="Access denied to this conversation"
                    )
                conversation_id = conversation.id
            except ValueError:
                # Invalid UUID format
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Invalid conversation ID format"
                )
        else:
            # Create new conversation
            conversation = orchestrator.create_conversation(
                session=session,
                user_id=current_user_id,
                title="New Chat"
            )
            conversation_id = conversation.id

        # Execute agent
        result = await orchestrator.execute_agent(
            session=session,
            conversation_id=conversation_id,
            user_message=request.message,
            user_id=current_user_id
        )

        return ChatResponse(**result)

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Chat processing failed: {str(e)}"
        )


@router.get(
    "/conversations",
    response_model=List[ConversationResponse],
    summary="List user's conversations"
)
def get_conversations(
    current_user_id: UUID = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """
    Retrieve all conversations for the authenticated user.

    Conversations are ordered by most recently updated.
    """
    try:
        conversations = session.exec(
            select(Conversation)
            .where(Conversation.user_id == current_user_id)
            .where(Conversation.archived_at.is_(None))
            .order_by(Conversation.updated_at.desc())
        ).all()

        return [
            ConversationResponse(
                id=str(conv.id),
                title=conv.title or "New Chat",
                created_at=conv.created_at.isoformat(),
                updated_at=conv.updated_at.isoformat()
            )
            for conv in conversations
        ]

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve conversations: {str(e)}"
        )


@router.get(
    "/conversations/{conversation_id}",
    response_model=List[MessageResponse],
    summary="Get conversation history"
)
def get_conversation_messages(
    conversation_id: UUID,
    current_user_id: UUID = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """
    Retrieve message history for a specific conversation.

    Conversation must belong to the authenticated user.
    """
    try:
        # Verify conversation exists and belongs to user
        conversation = session.get(Conversation, conversation_id)
        if not conversation:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Conversation not found"
            )
        if conversation.user_id != current_user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied to this conversation"
            )

        # Get messages
        messages = session.exec(
            select(Message)
            .where(Message.conversation_id == conversation_id)
            .order_by(Message.sequence_number.asc())
        ).all()

        return [
            MessageResponse(
                id=str(msg.id),
                role=msg.role,
                content=msg.content,
                has_tool_calls=msg.has_tool_calls,
                created_at=msg.created_at.isoformat()
            )
            for msg in messages
        ]

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve messages: {str(e)}"
        )


@router.post(
    "/extract-document",
    summary="Extract text from uploaded document"
)
async def extract_document_text(
    file: UploadFile = File(...),
    current_user_id: UUID = Depends(get_current_user)
):
    """
    Extract text from uploaded document (PDF, DOCX, or TXT).

    Returns the extracted text that can be edited and sent to the chatbot.
    """
    try:
        # Validate file size (max 10MB)
        MAX_FILE_SIZE = 10 * 1024 * 1024
        content = await file.read()
        await file.seek(0)  # Reset file pointer

        if len(content) > MAX_FILE_SIZE:
            raise HTTPException(
                status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                detail="File size exceeds 10MB limit"
            )

        # Extract text from document
        extracted_text = await DocumentProcessor.extract_text(file)

        return {
            "text": extracted_text,
            "filename": file.filename,
            "file_type": file.filename.split('.')[-1].upper() if file.filename else "UNKNOWN"
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to process document: {str(e)}"
        )
