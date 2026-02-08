"""
Test script to verify the chat endpoint implementation
"""
import asyncio
import json
from fastapi.testclient import TestClient
from main import app

def test_chat_endpoint():
    client = TestClient(app)

    # Test the chat endpoint
    response = client.post(
        "/api/mock-user-id/chat",
        json={"message": "Hello, how can you help me?"},
        headers={"Content-Type": "application/json"}
    )

    print(f"Status Code: {response.status_code}")

    # Check if the response is what we expect
    if response.status_code == 200:
        data = response.json()
        print("✅ Chat endpoint is working!")
        print(f"   - Conversation ID: {data.get('conversation_id')}")
        print(f"   - Content: {data.get('content')}")
        print(f"   - Tool Calls: {data.get('tool_calls')}")
        print(f"   - Timestamp: {data.get('timestamp')}")
    else:
        print(f"❌ Chat endpoint failed with status {response.status_code}")
        print(f"   - Detail: {response.json().get('detail', 'Unknown error')}")

if __name__ == "__main__":
    test_chat_endpoint()