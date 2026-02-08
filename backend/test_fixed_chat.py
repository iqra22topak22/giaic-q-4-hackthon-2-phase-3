from app.main import app
from fastapi.testclient import TestClient
import traceback

def test_chat_endpoint():
    # Test the endpoint
    with TestClient(app) as client:
        try:
            print("Making request to chat endpoint...")
            response = client.post('/api/mock-user-id/chat', json={'message': 'Hello'}, headers={'Content-Type': 'application/json'})
            print('Response status:', response.status_code)
            print('Response content:', response.text)
        except Exception as e:
            print('Exception occurred:')
            traceback.print_exc()

if __name__ == "__main__":
    test_chat_endpoint()