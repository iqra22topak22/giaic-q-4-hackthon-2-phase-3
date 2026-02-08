# Simple test to isolate the issue
import os
from main import app
from fastapi.testclient import TestClient

# Set environment variables for testing
os.environ["ENVIRONMENT"] = "development"
os.environ["DATABASE_URL"] = "sqlite+aiosqlite:///./test_todo_app.db"

def test_basic():
    try:
        print("Creating TestClient...")
        client = TestClient(app)
        print("Making request to health endpoint...")
        response = client.get('/')
        print('Health response status:', response.status_code)
        print('Health response content:', response.text)
        
        print("Making request to chat endpoint...")
        response = client.post('/api/mock-user-id/chat', 
                              json={'message': 'Hello'}, 
                              headers={'Content-Type': 'application/json'})
        print('Chat response status:', response.status_code)
        print('Chat response content:', response.text)
    except Exception as e:
        print('Exception occurred:', str(e))
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_basic()