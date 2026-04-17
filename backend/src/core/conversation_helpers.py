from sqlmodel import Session, select, func
from uuid import UUID
from typing import List
from src.models.message import Message


def get_next_sequence_number(
    session: Session,
    conversation_id: UUID
) -> int:
    """
    Get next sequence number for a conversation.

    Returns the next available sequence number by finding the max
    and incrementing by 1.
    """
    result = session.exec(
        select(func.max(Message.sequence_number))
        .where(Message.conversation_id == conversation_id)
    ).one()

    return (result or 0) + 1


def get_conversation_history(
    session: Session,
    conversation_id: UUID,
    max_tokens: int = 100000,
    max_messages: int = 50
) -> List[Message]:
    """
    Retrieve messages that fit within token budget and message limit.

    Implements token-based context window management with fallback
    to message count limit for stateless conversation reconstruction.

    Args:
        session: Database session
        conversation_id: UUID of conversation
        max_tokens: Maximum tokens to include (default 100k)
        max_messages: Maximum message count fallback (default 50)

    Returns:
        List of messages in chronological order
    """
    # Get messages in reverse order (newest first)
    query = (
        select(Message)
        .where(Message.conversation_id == conversation_id)
        .order_by(Message.sequence_number.desc())
        .limit(max_messages)
    )

    messages = session.exec(query).all()

    # Calculate cumulative tokens
    selected_messages = []
    cumulative_tokens = 0

    for message in messages:
        # Estimate tokens if not calculated (rough estimate: 4 chars per token)
        message_tokens = message.token_count or len(message.content) // 4

        if cumulative_tokens + message_tokens > max_tokens:
            break

        selected_messages.append(message)
        cumulative_tokens += message_tokens

    # Return in chronological order
    return list(reversed(selected_messages))


def format_messages_for_agent(messages: List[Message]) -> List[dict]:
    """
    Convert database Message objects to OpenAI API format.

    Args:
        messages: List of Message objects from database

    Returns:
        List of message dicts in OpenAI format
    """
    return [
        {
            "role": msg.role,
            "content": msg.content
        }
        for msg in messages
    ]
