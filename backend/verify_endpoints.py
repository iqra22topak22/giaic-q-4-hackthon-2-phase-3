"""
Simple test to verify the chat endpoint is registered
"""
from app.main import app

def test_endpoint_registered():
    # Check if the chat endpoint is registered
    paths = [route.path for route in app.routes]
    
    print("Registered paths:")
    for path in sorted(paths):
        print(f"  - {path}")
    
    # Check if our chat endpoint is in the list
    chat_path = "/api/{user_id}/chat"
    if chat_path in paths:
        print(f"\n[SUCCESS] Chat endpoint {chat_path} is registered!")
    else:
        print(f"\n[ERROR] Chat endpoint {chat_path} is NOT registered!")

    # Also check for other expected paths
    expected_paths = ["/api/auth/login", "/api/auth/register", "/api/{user_id}/tasks"]
    for path in expected_paths:
        if path in paths:
            print(f"[SUCCESS] {path} is registered")
        else:
            print(f"[ERROR] {path} is NOT registered")

if __name__ == "__main__":
    test_endpoint_registered()