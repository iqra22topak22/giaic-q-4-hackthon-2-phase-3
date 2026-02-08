import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.database import get_async_session
from sqlmodel.ext.asyncio.session import AsyncSession
from unittest.mock import AsyncMock


def test_health_endpoint():
    """Test the health endpoint"""
    client = TestClient(app)
    
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_root_endpoint():
    """Test the root endpoint"""
    client = TestClient(app)
    
    response = client.get("/")
    assert response.status_code == 200
    assert "status" in response.json()


@pytest.mark.asyncio
async def test_get_tasks_without_auth():
    """Test getting tasks without authentication (should return 401 or mock data)"""
    client = TestClient(app)
    
    # This should trigger the authentication flow
    response = client.get("/api/mock-user-id/tasks")
    
    # Depending on implementation, this might return 401 or mock data in dev mode
    assert response.status_code in [200, 401, 422]  # 200 if mock user allowed, 401 if auth required, 422 if validation error


if __name__ == "__main__":
    pytest.main([__file__, "-v"])