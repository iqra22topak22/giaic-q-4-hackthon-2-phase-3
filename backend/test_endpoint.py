from main import app
from fastapi.testclient import TestClient

client = TestClient(app)

print("Testing the chat endpoint...")

# Test the chat endpoint
response = client.post(
    "/api/test-user/chat",
    json={"message": "Hello, how can you help me?"},
    headers={"Content-Type": "application/json"}
)

print(f"Status Code: {response.status_code}")
print(f"Response Text: {response.text}")

if response.status_code == 200:
    try:
        data = response.json()
        print("✅ Chat endpoint is working!")
        print(f"   - Conversation ID: {data.get('conversation_id')}")
        print(f"   - Content: {data.get('content')}")
        print(f"   - Tool Calls: {data.get('tool_calls')}")
        print(f"   - Timestamp: {data.get('timestamp')}")
    except Exception as e:
        print(f"❌ Could not parse JSON response: {e}")
else:
    print(f"❌ Chat endpoint failed with status {response.status_code}")
    try:
        error_detail = response.json().get('detail', 'Unknown error')
        print(f"   - Detail: {error_detail}")
    except:
        print(f"   - Raw response: {response.text}")