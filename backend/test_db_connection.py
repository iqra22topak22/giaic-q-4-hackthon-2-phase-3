"""Test script to verify database connection to Neon"""
import asyncio
from sqlmodel.ext.asyncio.session import AsyncSession
from app.database import engine, create_db_and_tables
from app.models.user import User
from sqlmodel import select


async def test_database():
    print("Testing database connection...")
    
    try:
        # Test creating tables
        await create_db_and_tables()
        print("[OK] Tables created successfully")

        # Test getting a session
        async with AsyncSession(engine) as session:
            print("[OK] Successfully connected to database")

            # Test querying users (should be empty initially)
            users = await session.exec(select(User))
            user_list = users.all()
            print(f"[OK] Retrieved users: {len(user_list)} users found")

        print("\n[OK] Database connection test completed successfully!")

    except Exception as e:
        print(f"[ERROR] Database connection test failed: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(test_database())