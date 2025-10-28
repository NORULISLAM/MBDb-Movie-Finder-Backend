import pytest
from fastapi import status


class TestHealthEndpoints:
    """Test health and root endpoints."""
    
    def test_health_check(self, client):
        """Test health check endpoint."""
        response = client.get("/healthz")
        
        assert response.status_code == status.HTTP_200_OK
        assert response.json()["ok"] is True
        assert response.json()["status"] == "healthy"
    
    def test_root_endpoint(self, client):
        """Test root endpoint."""
        response = client.get("/")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "message" in data
        assert data["message"] == "Movies API"
        assert data["version"] == "1.0.0"
        assert "/docs" in data["docs"]
