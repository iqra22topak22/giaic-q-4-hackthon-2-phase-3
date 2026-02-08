"""Conversation service for the Todo AI Chatbot."""
from datetime import datetime
from typing import List, Optional
from sqlmodel import Session, select
from app.models.conversation import Conversation, ConversationCreate, ConversationUpdate


class ConversationService:
    """Service class for handling conversation operations."""

    def create_conversation(self, session: Session, conversation_data: ConversationCreate) -> Conversation:
        """Create a new conversation."""
        conversation = Conversation.model_validate(conversation_data)
        session.add(conversation)
        session.commit()
        session.refresh(conversation)
        return conversation

    def get_conversation_by_id(self, session: Session, conversation_id: int) -> Optional[Conversation]:
        """Get a conversation by its ID."""
        return session.get(Conversation, conversation_id)

    def get_conversations_by_user(self, session: Session, user_id: str) -> List[Conversation]:
        """Get all conversations for a specific user."""
        statement = select(Conversation).where(Conversation.user_id == user_id)
        return session.exec(statement).all()

    def update_conversation(self, session: Session, conversation_id: int, conversation_update: ConversationUpdate) -> Optional[Conversation]:
        """Update a conversation."""
        conversation = session.get(Conversation, conversation_id)
        if conversation:
            for key, value in conversation_update.model_dump(exclude_unset=True).items():
                setattr(conversation, key, value)
            conversation.updated_at = datetime.utcnow()
            session.add(conversation)
            session.commit()
            session.refresh(conversation)
        return conversation

    def delete_conversation(self, session: Session, conversation_id: int) -> bool:
        """Delete a conversation."""
        conversation = session.get(Conversation, conversation_id)
        if conversation:
            session.delete(conversation)
            session.commit()
            return True
        return False


# Global instance
conversation_service = ConversationService()