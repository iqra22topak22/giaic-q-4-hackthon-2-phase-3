"""Test script to verify user registration works with Neon database"""
import asyncio
from sqlmodel.ext.asyncio.session import AsyncSession
from app.database import engine, create_db_and_tables
from app.models.user import User, UserCreate
from app.user_auth.service import create_user
from app.core.security import get_password_hash


async def test_user_registration():
    print("Testing user registration...")
    
    try:
        # Create tables if they don't exist
        await create_db_and_tables()
        print("[OK] Tables verified/created")
        
        # Create a new user
        async with AsyncSession(engine) as session:
            user_data = UserCreate(
                username="testuser",
                email="test@example.com",
                password="securepassword123"
            )
            
            # Create the user using the service function
            created_user = await create_user(session, user_data)
            print(f"[OK] User created successfully: {created_user.username} (ID: {created_user.id})")
            
            # Verify the user was saved by retrieving it
            retrieved_user = await session.get(User, created_user.id)
            if retrieved_user:
                print(f"[OK] User retrieved from database: {retrieved_user.username}")
            else:
                print("[ERROR] User not found in database after creation")
                
        print("\n[OK] User registration test completed successfully!")
        
    except Exception as e:
        print(f"[ERROR] User registration test failed: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(test_user_registration())