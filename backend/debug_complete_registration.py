#!/usr/bin/env python3
"""Debug script to test the complete registration flow"""

import asyncio
from sqlmodel import SQLModel, create_engine
from sqlmodel.ext.asyncio.session import AsyncSession
from sqlalchemy.ext.asyncio import create_async_engine
from app.models.user import User, UserCreate
from app.core.security import get_password_hash
from app.config import settings
import tempfile
import os

async def test_complete_registration():
    # Create a temporary SQLite database for testing
    temp_db = tempfile.NamedTemporaryFile(delete=False, suffix='.db')
    temp_db.close()
    
    # Use the temporary database
    temp_db_url = f"sqlite+aiosqlite:///{temp_db.name}"
    
    # Create the async engine
    engine = create_async_engine(temp_db_url)
    
    # Create tables
    async with engine.begin() as conn:
        await conn.run_sync(SQLModel.metadata.create_all)
    
    # Create a session
    async with AsyncSession(engine) as session:
        # Create a UserCreate object
        user_create = UserCreate(
            username="testuser",
            email="test@example.com",
            password="shortpass"
        )
        
        print(f"UserCreate object: {user_create}")
        print(f"Password: {user_create.password} (length: {len(user_create.password)})")
        
        # Hash the password (this is where the error might occur)
        try:
            hashed_password = get_password_hash(user_create.password)
            print(f"Password hashed successfully: {hashed_password[:20]}...")
        except Exception as e:
            print(f"Error hashing password: {e}")
            import traceback
            traceback.print_exc()
            return
        
        # Create the user object
        db_user = User(
            username=user_create.username,
            email=user_create.email,
            hashed_password=hashed_password
        )
        
        print(f"User object created: {db_user}")
        
        # Add to session and commit (this might trigger validation)
        try:
            session.add(db_user)
            await session.commit()
            await session.refresh(db_user)
            print(f"User saved successfully: {db_user.id}")
        except Exception as e:
            print(f"Error saving user: {e}")
            import traceback
            traceback.print_exc()
    
    # Clean up
    os.unlink(temp_db.name)

if __name__ == "__main__":
    asyncio.run(test_complete_registration())