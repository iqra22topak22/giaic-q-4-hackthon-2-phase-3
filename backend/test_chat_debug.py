#!/usr/bin/env python3
"""
Debug script to test the chat functionality step by step
"""

import asyncio
from sqlmodel.ext.asyncio.session import AsyncSession
from app.database import get_async_session, engine
from app.models.conversation import Conversation, ConversationCreate
from app.models.message import Message, MessageCreate, MessageRole
from app.api.v1.chat import ChatRequest
from sqlmodel import select
import cohere
import os

async def test_chat_functionality():
    print("Testing chat functionality step by step...")

    # Get database session
    async with AsyncSession(engine) as session:
        print("[OK] Database session acquired")

        # Test 1: Create a conversation
        user_id = "test_user"
        message_content = "Hello, how are you?"

        print(f"Creating conversation for user: {user_id}")
        conversation_data = ConversationCreate(
            title=message_content[:50] + "..." if len(message_content) > 50 else message_content,
            user_id=user_id
        )

        conversation_obj = Conversation(
            title=conversation_data.title,
            user_id=conversation_data.user_id
        )

        session.add(conversation_obj)
        await session.commit()
        await session.refresh(conversation_obj)
        print(f"[OK] Conversation created with ID: {conversation_obj.id}")

        # Test 2: Create and save user message
        print("Creating user message...")
        message_obj = Message(
            conversation_id=conversation_obj.id,
            role=MessageRole.user,
            content=message_content
        )

        session.add(message_obj)
        await session.commit()
        await session.refresh(message_obj)
        print(f"[OK] User message saved with ID: {message_obj.id}")

        # Test 3: Test Cohere API
        print("Testing Cohere API...")
        cohere_api_key = os.getenv("COHERE_API_KEY")
        if not cohere_api_key:
            print("[ERROR] Cohere API key not found!")
            return

        try:
            co = cohere.Client(cohere_api_key)

            # Get recent messages for context
            recent_messages_stmt = select(Message).where(
                Message.conversation_id == conversation_obj.id
            ).order_by(Message.timestamp.desc()).limit(10)

            recent_messages_result = await session.exec(recent_messages_stmt)
            recent_messages = recent_messages_result.all()
            print(f"[OK] Retrieved {len(recent_messages)} recent messages")

            # Prepare chat history for Cohere
            chat_history = []
            for msg in reversed(recent_messages):
                role = "USER" if msg.role == MessageRole.user else "CHATBOT"
                chat_history.append({"role": role, "message": msg.content})

            print(f"[OK] Prepared chat history with {len(chat_history)} messages")

            # Generate response from Cohere
            print("Calling Cohere API...")
            response = co.chat(
                message=message_content,
                chat_history=chat_history,
                model="command-r-plus-08-2024"
            )

            ai_response = response.text
            print(f"[OK] Cohere response received: {ai_response[:100]}...")

            # Test 4: Save AI response
            print("Saving AI response...")
            ai_message_obj = Message(
                conversation_id=conversation_obj.id,
                role=MessageRole.assistant,
                content=ai_response
            )

            session.add(ai_message_obj)
            await session.commit()
            await session.refresh(ai_message_obj)
            print(f"[OK] AI response saved with ID: {ai_message_obj.id}")

            print("\n[SUCCESS] All tests passed! Chat functionality is working correctly.")
            print(f"Final result: {ai_response[:200]}...")

        except Exception as e:
            print(f"[ERROR] Cohere API error: {str(e)}")
            import traceback
            traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_chat_functionality())