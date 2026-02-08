"""Integration tests for the Todo AI Chatbot system.

This module contains end-to-end tests to verify that all components
of the AI chatbot system work together correctly.
"""
import pytest
from fastapi.testclient import TestClient
from sqlmodel import Session, select
from unittest.mock import patch
import os

from app.main import app
from app.models.user import User
from app.models.task import Task
from app.models.conversation import Conversation
from app.models.message import Message
from app.core.security import create_access_token
from app.database import engine


@pytest.fixture
def client():
    """Create a test client for the API."""
    with TestClient(app) as c:
        yield c


@pytest.fixture
def test_user():
    """Create a test user."""
    with Session(engine) as session:
        # Create a test user
        user = User(
            email="test@example.com",
            username="testuser",
            hashed_password="hashed_test_password"
        )
        session.add(user)
        session.commit()
        session.refresh(user)
        return user


@pytest.fixture
def auth_headers(test_user):
    """Generate authentication headers for the test user."""
    token = create_access_token(data={"sub": test_user.email, "user_id": test_user.id})
    return {"Authorization": f"Bearer {token}"}


def test_chatbot_end_to_end_flow(client, test_user, auth_headers):
    """Test the complete end-to-end flow of the chatbot system."""
    # Test 1: Send a message to create a new conversation
    response = client.post(
        f"/api/{test_user.id}/chat",
        json={"message": "I want to add a task: Buy groceries"},
        headers=auth_headers
    )
    
    assert response.status_code == 200
    data = response.json()
    assert "conversation_id" in data
    assert "response" in data
    assert "tool_calls" in data
    
    conversation_id = data["conversation_id"]
    
    # Verify that a conversation was created in the database
    with Session(engine) as session:
        conversation = session.get(Conversation, conversation_id)
        assert conversation is not None
        assert conversation.user_id == test_user.id
        
        # Verify that messages were saved
        messages = session.exec(
            select(Message).where(Message.conversation_id == conversation_id)
        ).all()
        assert len(messages) == 2  # User message + Assistant response
        
        # Verify that a task was created via the tool call
        tasks = session.exec(select(Task).where(Task.user_id == test_user.id)).all()
        assert len(tasks) >= 1  # At least one task should have been created


def test_chatbot_continuation_in_same_conversation(client, test_user, auth_headers):
    """Test that the chatbot can continue a conversation."""
    # First, create a conversation
    response = client.post(
        f"/api/{test_user.id}/chat",
        json={"message": "I want to add a task: Walk the dog"},
        headers=auth_headers
    )
    
    assert response.status_code == 200
    data = response.json()
    conversation_id = data["conversation_id"]
    assert conversation_id is not None
    
    # Now continue the conversation
    response = client.post(
        f"/api/{test_user.id}/chat",
        json={
            "message": "What tasks do I have?",
            "conversation_id": conversation_id
        },
        headers=auth_headers
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["conversation_id"] == conversation_id  # Same conversation
    
    # Verify that more messages were added to the same conversation
    with Session(engine) as session:
        messages = session.exec(
            select(Message).where(Message.conversation_id == conversation_id)
        ).all()
        assert len(messages) >= 4  # Previous messages + new user message + new assistant response


def test_chatbot_user_isolation(client, test_user, auth_headers):
    """Test that users cannot access each other's conversations."""
    # Create a conversation for the first user
    response = client.post(
        f"/api/{test_user.id}/chat",
        json={"message": "I want to add a task: My private task"},
        headers=auth_headers
    )
    
    assert response.status_code == 200
    data = response.json()
    conversation_id = data["conversation_id"]
    assert conversation_id is not None
    
    # Create another test user
    with Session(engine) as session:
        other_user = User(
            email="other@example.com",
            username="otheruser",
            hashed_password="hashed_other_password"
        )
        session.add(other_user)
        session.commit()
        session.refresh(other_user)
    
    # Try to access the first user's conversation with the second user's token
    other_user_token = create_access_token(data={"sub": other_user.email, "user_id": other_user.id})
    other_user_headers = {"Authorization": f"Bearer {other_user_token}"}
    
    response = client.post(
        f"/api/{other_user.id}/chat",  # Using other user's ID
        json={
            "message": "Continue my previous conversation",
            "conversation_id": conversation_id  # Trying to access first user's conversation
        },
        headers=other_user_headers
    )
    
    # This should fail with a 403 Forbidden error
    assert response.status_code == 403


@patch.dict(os.environ, {"OPENAI_API_KEY": "test-key"})
def test_chatbot_with_mocked_openai(client, test_user, auth_headers):
    """Test the chatbot with mocked OpenAI responses."""
    # Mock the OpenAI API call to return predictable responses
    with patch('backend.src.agents.todo_agent.TodoAgent.run') as mock_run:
        mock_run.return_value = {
            "response": "I've added your task: Buy groceries",
            "tool_calls": [{
                "id": "call_abc123",
                "function": {
                    "name": "add_task",
                    "arguments": '{"title": "Buy groceries", "user_id": "' + test_user.id + '"}'
                },
                "type": "function"
            }],
            "user_id": test_user.id
        }
        
        response = client.post(
            f"/api/{test_user.id}/chat",
            json={"message": "Add a task: Buy groceries"},
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "Buy groceries" in data["response"]
        
        # Verify that the tool was called and the task was created
        with Session(engine) as session:
            tasks = session.exec(
                select(Task).where(Task.user_id == test_user.id).where(Task.title == "Buy groceries")
            ).all()
            assert len(tasks) >= 1


def test_chatbot_invalid_jwt_token(client, test_user):
    """Test that the chatbot endpoint rejects invalid JWT tokens."""
    response = client.post(
        f"/api/{test_user.id}/chat",
        json={"message": "Hello"},
        headers={"Authorization": "Bearer invalid_token"}
    )
    
    assert response.status_code == 401  # Unauthorized


def test_chatbot_mismatched_user_id(client, test_user, auth_headers):
    """Test that the chatbot rejects requests with mismatched user IDs."""
    # Create another user
    with Session(engine) as session:
        other_user = User(
            email="other2@example.com",
            username="otheruser2",
            hashed_password="hashed_other_password2"
        )
        session.add(other_user)
        session.commit()
        session.refresh(other_user)
    
    # Try to access the chat endpoint with a token from one user but user_id from another
    response = client.post(
        f"/api/{other_user.id}/chat",  # Different user ID in path
        json={"message": "Hello"},
        headers=auth_headers  # Token for test_user, but path for other_user
    )
    
    assert response.status_code == 403  # Forbidden


if __name__ == "__main__":
    pytest.main([__file__])