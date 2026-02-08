"""Message model for the Todo AI Chatbot."""
from datetime import datetime
from typing import Optional
from sqlmodel import SQLModel, Field, Relationship
from sqlalchemy import JSON
from enum import Enum


class MessageRole(str, Enum):
    """Enumeration of possible message roles."""
    user = "user"
    assistant = "assistant"
    system = "system"


class MessageBase(SQLModel):
    """Base class for Message model."""
    conversation_id: int = Field(index=True, foreign_key="conversation.id")
    role: MessageRole
    content: str = Field(sa_column_kwargs={"nullable": False})
    tool_calls: Optional[dict] = Field(default=None, sa_type=JSON)
    metadata_: Optional[dict] = Field(default=None, sa_type=JSON, alias="metadata")


class Message(MessageBase, table=True):
    """Message model representing a single message in a conversation."""
    id: Optional[int] = Field(default=None, primary_key=True)
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    
    # Relationship to conversation
    conversation: Optional["Conversation"] = Relationship(back_populates="messages")


class MessageRead(MessageBase):
    """Schema for reading message data."""
    id: int
    timestamp: datetime


class MessageCreate(MessageBase):
    """Schema for creating a new message."""
    pass


class MessageUpdate(SQLModel):
    """Schema for updating a message."""
    content: Optional[str] = None
    tool_calls: Optional[dict] = Field(default=None, sa_type=JSON)
    metadata_: Optional[dict] = Field(default=None, sa_type=JSON, alias="metadata")