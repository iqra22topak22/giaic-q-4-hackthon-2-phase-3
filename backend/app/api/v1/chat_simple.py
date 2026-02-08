from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel.ext.asyncio.session import AsyncSession
from app.auth import get_current_user_optional
from app.database import get_async_session
from app.models.conversation import ConversationCreate, Conversation
from app.models.message import MessageCreate, Message, MessageRole
from pydantic import BaseModel
from typing import Optional
import cohere
import os
from sqlmodel import select

router = APIRouter(tags=["chat"])

# Pydantic models for request/response
class ChatRequest(BaseModel):
    message: str
    conversation_id: Optional[int] = None  # If provided, continue existing conversation


class ChatResponse(BaseModel):
    success: bool
    message: str
    conversation_id: int
    response: str  # AI-generated response


@router.post("/{user_id}/chat", response_model=ChatResponse)
async def chat_with_ai(
    user_id: str,
    chat_request: ChatRequest
):
    """
    Simplified chat endpoint for testing
    """
    return ChatResponse(
        success=True,
        message="Test response",
        conversation_id=1,
        response="Test AI response"
    )


# Test endpoint
@router.get("/test")
async def test_endpoint():
    return {"message": "Test successful"}