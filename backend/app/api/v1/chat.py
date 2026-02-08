from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlmodel.ext.asyncio.session import AsyncSession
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
    request: Request,
    user_id: str,
    chat_request: ChatRequest,
    session: AsyncSession = Depends(get_async_session)
):
    """
    Chat with the AI assistant. Creates a new conversation if none exists,
    or continues an existing one if conversation_id is provided.
    """
    try:
        # Verify JWT token and extract user identity
        from app.config import settings
        from app.auth import verify_token
        from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

        # Determine the current user ID based on environment
        if settings.ENVIRONMENT in ["development", "local_with_db"]:
            # In development, allow access to any user ID without strict validation
            current_user_id = user_id
        else:
            # In production, require strict validation
            # Get the current user ID from the token manually
            auth_header = request.headers.get("Authorization")
            if not auth_header:
                raise HTTPException(
                    status_code=401,
                    detail="Authorization header is missing",
                    headers={"WWW-Authenticate": "Bearer"},
                )

            try:
                scheme, param = auth_header.split(" ", 1)
                if scheme.lower() != "bearer":
                    raise HTTPException(
                        status_code=401,
                        detail="Invalid authentication scheme",
                        headers={"WWW-Authenticate": "Bearer"},
                    )
            except ValueError:
                raise HTTPException(
                    status_code=401,
                    detail="Invalid authorization header format",
                    headers={"WWW-Authenticate": "Bearer"},
                )

            # Verify the token and extract user_id
            try:
                payload = verify_token(param)
                current_user_id = payload.get("user_id") or payload.get("sub")
                if not current_user_id:
                    raise HTTPException(
                        status_code=401,
                        detail="Could not validate credentials",
                        headers={"WWW-Authenticate": "Bearer"},
                    )
            except HTTPException:
                # Re-raise HTTP exceptions (like 401)
                raise
            except Exception:
                # If any error occurs during auth, raise 401
                raise HTTPException(status_code=401, detail="Invalid or expired token")

            if current_user_id != user_id:
                raise HTTPException(status_code=403, detail="Access denied: user_id in path does not match JWT user_id")

        print(f"DEBUG: Received user_id={user_id}, current_user_id={current_user_id}")

        # Verify that the user_id in the path matches the authenticated user
        if user_id != current_user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied: Cannot access another user's chat"
            )

        print(f"DEBUG: User validation passed, message='{chat_request.message}'")

        # Get or create conversation
        conversation = None
        if chat_request.conversation_id:
            # Try to get existing conversation
            print(f"DEBUG: Looking for existing conversation ID: {chat_request.conversation_id}")
            statement = select(Conversation).where(
                Conversation.id == chat_request.conversation_id,
                Conversation.user_id == user_id
            )
            result = await session.exec(statement)
            conversation = result.first()

            if not conversation:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Conversation not found or does not belong to the user"
                )
        else:
            # Create new conversation
            print("DEBUG: Creating new conversation")
            conversation_data = ConversationCreate(
                title=chat_request.message[:50] + "..." if len(chat_request.message) > 50 else chat_request.message,
                user_id=user_id
            )

            conversation_obj = Conversation(
                title=conversation_data.title,
                user_id=conversation_data.user_id
            )
            session.add(conversation_obj)
            await session.commit()
            await session.refresh(conversation_obj)
            conversation = conversation_obj
            print(f"DEBUG: New conversation created with ID: {conversation.id}")

        print(f"DEBUG: About to save user message to conversation {conversation.id}")

        # Save user's message
        user_message = Message(
            conversation_id=conversation.id,
            role=MessageRole.user,
            content=chat_request.message
        )
        session.add(user_message)
        await session.commit()
        await session.refresh(user_message)
        print(f"DEBUG: User message saved with ID: {user_message.id}")

        # Check if Cohere API key is valid
        cohere_api_key = os.getenv("COHERE_API_KEY")
        if not cohere_api_key:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Cohere API key not configured"
            )

        print("DEBUG: Starting Cohere API call...")

        # Get recent messages for context
        recent_messages_stmt = select(Message).where(
            Message.conversation_id == conversation.id
        ).order_by(Message.timestamp.desc()).limit(10)

        recent_messages_result = await session.exec(recent_messages_stmt)
        recent_messages = recent_messages_result.all()

        print(f"DEBUG: Found {len(recent_messages)} recent messages for context")

        # Prepare chat history for Cohere (reverse to get chronological order)
        chat_history = []
        for msg in reversed(recent_messages):
            role = "USER" if msg.role == MessageRole.user else "CHATBOT"
            chat_history.append({"role": role, "message": msg.content})

        print(f"DEBUG: Prepared chat history with {len(chat_history)} messages")

        # NOW call Cohere API (outside of database transaction context)
        try:
            # Commit the session before making the external API call to avoid async issues
            await session.commit()
            
            co = cohere.Client(cohere_api_key)

            # Generate response from Cohere
            response = co.chat(
                message=chat_request.message,
                chat_history=chat_history,
                model="command-r-plus-08-2024"
            )

            ai_response = response.text
            print(f"DEBUG: Cohere response received: {ai_response[:100]}...")

            # NOW save AI's response (back in async context)
            ai_message = Message(
                conversation_id=conversation.id,
                role=MessageRole.assistant,
                content=ai_response
            )
            session.add(ai_message)
            await session.commit()
            await session.refresh(ai_message)

            print("DEBUG: AI response saved successfully")

            return ChatResponse(
                success=True,
                message="AI response generated successfully",
                conversation_id=conversation.id,
                response=ai_response
            )
        except Exception as cohere_error:
            print(f"DEBUG: Cohere API error: {str(cohere_error)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Cohere API error: {str(cohere_error)}"
            )

    except HTTPException:
        # Re-raise HTTP exceptions as they are
        raise
    except Exception as e:
        print(f"DEBUG: Unexpected error in chat endpoint: {str(e)}")
        # Log the full traceback for debugging
        import traceback
        traceback.print_exc()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Unexpected error: {str(e)}"
        )