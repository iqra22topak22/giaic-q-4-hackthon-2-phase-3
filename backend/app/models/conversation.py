"""Conversation model for the Todo AI Chatbot."""
from datetime import datetime
from typing import Optional
from sqlmodel import SQLModel, Field, Relationship
from sqlalchemy import JSON
import uuid


class ConversationBase(SQLModel):
    """Base class for Conversation model."""
    title: str = Field(max_length=255)
    user_id: str = Field(max_length=255, index=True)
    metadata_: Optional[dict] = Field(default=None, sa_type=JSON, alias="metadata")


class Conversation(ConversationBase, table=True):
    """Conversation model representing a chat session."""
    id: Optional[int] = Field(default=None, primary_key=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow, nullable=False)
    
    # Relationship to messages
    messages: list["Message"] = Relationship(back_populates="conversation")


class ConversationRead(ConversationBase):
    """Schema for reading conversation data."""
    id: int
    created_at: datetime
    updated_at: datetime


class ConversationCreate(ConversationBase):
    """Schema for creating a new conversation."""
    pass


class ConversationUpdate(SQLModel):
    """Schema for updating a conversation."""
    title: Optional[str] = None
    metadata_: Optional[dict] = Field(default=None, sa_type=JSON, alias="metadata")