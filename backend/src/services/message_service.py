"""Message service for the Todo AI Chatbot."""
from datetime import datetime
from typing import List, Optional
from sqlmodel import Session, select
from app.models.message import Message, MessageCreate
from app.models.conversation import Conversation


class MessageService:
    """Service class for handling message operations."""

    def create_message(self, session: Session, message_data: MessageCreate) -> Message:
        """Create a new message."""
        message = Message.model_validate(message_data)
        session.add(message)
        session.commit()
        session.refresh(message)
        return message

    def get_message_by_id(self, session: Session, message_id: int) -> Optional[Message]:
        """Get a message by its ID."""
        return session.get(Message, message_id)

    def get_messages_by_conversation(self, session: Session, conversation_id: int) -> List[Message]:
        """Get all messages for a specific conversation."""
        statement = select(Message).where(Message.conversation_id == conversation_id).order_by(Message.timestamp)
        return session.exec(statement).all()

    def get_recent_messages_for_conversation(self, session: Session, conversation_id: int, limit: int = 10) -> List[Message]:
        """Get the most recent messages for a conversation."""
        statement = (
            select(Message)
            .where(Message.conversation_id == conversation_id)
            .order_by(Message.timestamp.desc())
            .limit(limit)
        )
        return session.exec(statement).all()


# Global instance
message_service = MessageService()