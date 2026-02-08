from pydantic import BaseModel
from typing import Optional

class ChatRequest(BaseModel):
    message: str
    conversation_id: Optional[int] = None

# Test creating an instance
req = ChatRequest(message="Hello")
print("Created request:", req)
print("Message:", req.message)
print("Conversation ID:", req.conversation_id)