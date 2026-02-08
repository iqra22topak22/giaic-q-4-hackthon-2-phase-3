#!/usr/bin/env python3
"""
Script to add a test user to the database for testing login functionality
"""
import asyncio
import hashlib
import secrets
from app.database import engine
from app.models.user import User
from sqlmodel import SQLModel, select
from sqlmodel.ext.asyncio.session import AsyncSession

def create_password_hash(password: str) -> str:
    """Generate a hash for the given password using SHA-256 with salt."""
    # Generate a random salt
    salt = secrets.token_hex(16)
    # Combine password and salt
    pwd_salt = password + salt
    # Hash the combination
    hashed_pwd = hashlib.sha256(pwd_salt.encode()).hexdigest()
    # Return salt + hashed password (first 32 chars for salt, rest for hash)
    return salt + hashed_pwd

async def add_test_user():
    # Create tables first
    async with engine.begin() as conn:
        await conn.run_sync(SQLModel.metadata.create_all)
    
    # Create a test user with known credentials
    username = "testuser"
    email = "test@example.com"
    password = "password123"  # Use a simple, known password
    
    # Create the password hash
    hashed_password = create_password_hash(password)
    
    # Add the user to the database
    async with AsyncSession(engine) as session:
        # Check if user already exists
        existing_user = await session.exec(select(User).where(User.username == username))
        if existing_user.first():
            print(f"User '{username}' already exists!")
            return
            
        # Create new user
        db_user = User(
            username=username,
            email=email,
            hashed_password=hashed_password
        )
        
        session.add(db_user)
        await session.commit()
        await session.refresh(db_user)
        
        print(f"Test user '{username}' added successfully!")
        print(f"Username: {username}")
        print(f"Email: {email}")
        print(f"Password: {password}")
        print(f"User ID: {db_user.id}")
        print("\nYou can now use these credentials to log in and test the application.")

if __name__ == "__main__":
    asyncio.run(add_test_user())