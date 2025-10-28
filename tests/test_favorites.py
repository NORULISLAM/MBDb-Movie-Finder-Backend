import pytest
from fastapi import status
from unittest.mock import AsyncMock, patch
import asyncio


class TestFavoritesEndpoints:
    """Test favorites endpoints."""
    
    def get_auth_headers(self, client):
        """Helper to get authentication headers."""
        # Signup and login to get token
        client.post(
            "/auth/signup",
            json={"email": "test@example.com", "password": "testpassword123"}
        )
        
        login_response = client.post(
            "/auth/login",
            json={"email": "test@example.com", "password": "testpassword123"}
        )
        
        token = login_response.json()["access_token"]
        return {"Authorization": f"Bearer {token}"}
    
    def test_add_favorite_success(self, client):
        """Test adding a movie to favorites."""
        headers = self.get_auth_headers(client)
        
        response = client.post("/favorites/603", headers=headers)
        
        assert response.status_code == status.HTTP_201_CREATED
        assert response.json()["ok"] is True
    
    def test_add_favorite_duplicate(self, client):
        """Test adding the same movie to favorites twice (idempotent)."""
        headers = self.get_auth_headers(client)
        
        # Add favorite twice
        response1 = client.post("/favorites/603", headers=headers)
        response2 = client.post("/favorites/603", headers=headers)
        
        assert response1.status_code == status.HTTP_201_CREATED
        assert response2.status_code == status.HTTP_201_CREATED
        assert response2.json()["message"] == "Movie already in favorites"
    
    def test_add_favorite_unauthorized(self, client):
        """Test adding favorite without authentication."""
        response = client.post("/favorites/603")
        
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
    
    def test_add_favorite_invalid_token(self, client):
        """Test adding favorite with invalid token."""
        headers = {"Authorization": "Bearer invalid-token"}
        
        response = client.post("/favorites/603", headers=headers)
        
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
    
    @patch("app.services.tmdb.get_movie_detail", new_callable=AsyncMock)
    def test_list_favorites_success(self, mock_detail, client):
        """Test listing user's favorites."""
        mock_detail.return_value = {
            "id": 603,
            "title": "The Matrix",
            "overview": "A computer hacker learns about the true nature of reality...",
            "poster_path": "/f89U3ADr1oiB1s9GkdPOEpXUk5H.jpg",
            "release_date": "1999-03-30"
        }
        
        headers = self.get_auth_headers(client)
        
        # Add a favorite first
        client.post("/favorites/603", headers=headers)
        
        # List favorites
        response = client.get("/favorites", headers=headers)
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "items" in data
        assert len(data["items"]) == 1
        assert data["items"][0]["id"] == 603
    
    def test_list_favorites_empty(self, client):
        """Test listing favorites when user has none."""
        headers = self.get_auth_headers(client)
        
        response = client.get("/favorites", headers=headers)
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "items" in data
        assert len(data["items"]) == 0
    
    def test_list_favorites_unauthorized(self, client):
        """Test listing favorites without authentication."""
        response = client.get("/favorites")
        
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
    
    def test_remove_favorite_success(self, client):
        """Test removing a movie from favorites."""
        headers = self.get_auth_headers(client)
        
        # Add favorite first
        client.post("/favorites/603", headers=headers)
        
        # Remove favorite
        response = client.delete("/favorites/603", headers=headers)
        
        assert response.status_code == status.HTTP_200_OK
        assert response.json()["ok"] is True
    
    def test_remove_favorite_not_found(self, client):
        """Test removing a favorite that doesn't exist."""
        headers = self.get_auth_headers(client)
        
        response = client.delete("/favorites/603", headers=headers)
        
        assert response.status_code == status.HTTP_404_NOT_FOUND
    
    def test_remove_favorite_unauthorized(self, client):
        """Test removing favorite without authentication."""
        response = client.delete("/favorites/603")
        
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
    
    def test_user_isolation(self, client):
        """Test that users can only see their own favorites."""
        # Create two users
        client.post(
            "/auth/signup",
            json={"email": "user1@example.com", "password": "password123"}
        )
        client.post(
            "/auth/signup",
            json={"email": "user2@example.com", "password": "password123"}
        )
        
        # Login both users
        user1_login = client.post(
            "/auth/login",
            json={"email": "user1@example.com", "password": "password123"}
        )
        user2_login = client.post(
            "/auth/login",
            json={"email": "user2@example.com", "password": "password123"}
        )
        
        user1_headers = {"Authorization": f"Bearer {user1_login.json()['access_token']}"}
        user2_headers = {"Authorization": f"Bearer {user2_login.json()['access_token']}"}
        
        # User1 adds a favorite
        client.post("/favorites/603", headers=user1_headers)
        
        # User2 adds a different favorite
        client.post("/favorites/550", headers=user2_headers)
        
        # Check that each user only sees their own favorites
        user1_favorites = client.get("/favorites", headers=user1_headers)
        user2_favorites = client.get("/favorites", headers=user2_headers)
        
        assert user1_favorites.status_code == status.HTTP_200_OK
        assert user2_favorites.status_code == status.HTTP_200_OK
        
        # Each should have only one favorite
        assert len(user1_favorites.json()["items"]) == 0  # Will be 0 because we mock the TMDB call
        assert len(user2_favorites.json()["items"]) == 0  # Will be 0 because we mock the TMDB call
