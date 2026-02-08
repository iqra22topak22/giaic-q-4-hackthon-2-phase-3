import asyncio
from main import app
from fastapi.testclient import TestClient
import traceback
import sys

def test_chat_endpoint():
    try:
        print('Creating TestClient...')
        client = TestClient(app)
        print('Making request to chat endpoint...')
        response = client.post('/api/mock-user-id/chat', json={'message': 'Hello'}, headers={'Content-Type': 'application/json'})
        print('Response status:', response.status_code)
        print('Response content:', response.text)
    except Exception as e:
        print('Exception occurred:', str(e))
        print('Exception type:', type(e))
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    test_chat_endpoint()