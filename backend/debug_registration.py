#!/usr/bin/env python3
"""Debug script to test the exact registration flow"""

from app.user_auth.service import create_user
from app.models.user import UserCreate
from app.database import get_async_session
from sqlmodel.ext.asyncio.session import AsyncSession
from app.user_auth.schemas import UserRegister

async def test_registration_flow():
    # Create a UserRegister object similar to what comes from the API
    user_reg = UserRegister(username="testuser", email="test@example.com", password="shortpass")
    print(f"UserRegister object created: {user_reg}")
    print(f"Password in UserRegister: {user_reg.password} (length: {len(user_reg.password)})")
    
    # Convert to UserCreate as done in the router
    user_create = UserCreate(username=user_reg.username, email=user_reg.email, password=user_reg.password)
    print(f"UserCreate object created: {user_create}")
    print(f"Password in UserCreate: {user_create.password} (length: {len(user_create.password)})")
    
    # Test the password hashing directly
    from app.core.security import get_password_hash
    
    try:
        hashed = get_password_hash(user_create.password)
        print(f"Password hashed successfully: {hashed[:20]}...")
    except Exception as e:
        print(f"Error hashing password: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    import asyncio
    asyncio.run(test_registration_flow())