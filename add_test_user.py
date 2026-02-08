#!/usr/bin/env python3
"""
Script to add a test user to the database for testing login functionality
"""
import asyncio
import sqlite3
import hashlib
import secrets
from pathlib import Path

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
    # Create a test user with known credentials
    username = "testuser"
    email = "test@example.com"
    password = "password123"  # Use a simple, known password
    
    # Create the password hash
    hashed_password = create_password_hash(password)
    
    # Connect to the SQLite database
    db_path = Path("backend/todo_app.db")
    if not db_path.exists():
        print(f"Database not found at {db_path}. Creating a new one...")
    
    conn = sqlite3.connect(str(db_path))
    cursor = conn.cursor()
    
    # Create the user table if it doesn't exist (basic schema)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS user (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            email TEXT UNIQUE NOT NULL,
            hashed_password TEXT NOT NULL,
            is_active BOOLEAN DEFAULT 1,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    try:
        # Insert the test user
        cursor.execute("""
            INSERT INTO user (username, email, hashed_password)
            VALUES (?, ?, ?)
        """, (username, email, hashed_password))
        
        conn.commit()
        print(f"Test user '{username}' added successfully!")
        print(f"Username: {username}")
        print(f"Email: {email}")
        print(f"Password: {password}")
        print("\nYou can now use these credentials to log in and test the application.")
    except sqlite3.IntegrityError as e:
        print(f"User already exists: {e}")
    finally:
        conn.close()

if __name__ == "__main__":
    asyncio.run(add_test_user())