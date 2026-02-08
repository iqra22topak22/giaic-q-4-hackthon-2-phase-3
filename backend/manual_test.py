"""
Test script to manually test the chat functionality
"""
import asyncio
from sqlmodel.ext.asyncio.session import AsyncSession
from app.database import get_async_session
from app.auth import get_current_user_optional
from app.api.v1.chat import chat_with_ai, ChatRequest

async def manual_test():
    # Simulate the parameters that would be passed to the endpoint
    user_id = "mock-user-id"
    chat_request = ChatRequest(message="Hello, how can you help me?")
    current_user_id = "mock-user-id"  # Simulating the authenticated user
    
    # Get a session
    session_gen = get_async_session()
    session = await session_gen.__anext__()
    
    try:
        # Call the function directly
        result = await chat_with_ai(
            user_id=user_id,
            chat_request=chat_request,
            current_user_id=current_user_id,
            session=session
        )
        print("Success:", result)
    except Exception as e:
        print(f"Error: {e}")
    finally:
        # Close the session
        await session.close()

if __name__ == "__main__":
    asyncio.run(manual_test())