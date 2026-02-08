#!/usr/bin/env python3
"""Debug script to test password hashing"""

from app.core.security import get_password_hash

def test_password_hashing():
    # Test with a short password
    short_pass = "shortpass"
    print(f"Testing password: '{short_pass}' (length: {len(short_pass)})")
    
    try:
        hashed = get_password_hash(short_pass)
        print(f"Successfully hashed: {hashed[:20]}...")
    except Exception as e:
        print(f"Error hashing short password: {e}")
    
    # Test with a long password
    long_pass = "a" * 80  # 80 characters, exceeding the 72 limit
    print(f"\nTesting password: '{long_pass[:20]}...' (length: {len(long_pass)})")
    
    try:
        hashed = get_password_hash(long_pass)
        print(f"Successfully hashed: {hashed[:20]}...")
    except Exception as e:
        print(f"Error hashing long password: {e}")

if __name__ == "__main__":
    test_password_hashing()