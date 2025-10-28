import pytest
from fastapi import status
from app.core.security import hash_password, verify_password, create_token, decode_token


class TestAuthSecurity:
    """Test authentication security functions."""
    
    def test_hash_password(self):
        """Test password hashing."""
        password = "testpassword123"
        hashed = hash_password(password)
        
        assert hashed != password
        assert len(hashed) > 0
        assert verify_password(password, hashed)
    
    def test_verify_password(self):
        """Test password verification."""
        password = "testpassword123"
        wrong_password = "wrongpassword"
        hashed = hash_password(password)
        
        assert verify_password(password, hashed) is True
        assert verify_password(wrong_password, hashed) is False
    
    def test_create_and_decode_token(self):
        """Test JWT token creation and decoding."""
        email = "test@example.com"
        token = create_token(email)
        
        assert isinstance(token, str)
        assert len(token) > 0
        
        decoded_email = decode_token(token)
        assert decoded_email == email


class TestAuthEndpoints:
    """Test authentication endpoints."""
    
    def test_signup_success(self, client):
        """Test successful user signup."""
        response = client.post(
            "/auth/signup",
            json={"email": "test@example.com", "password": "testpassword123"}
        )
        
        assert response.status_code == status.HTTP_201_CREATED
        assert response.json()["ok"] is True
    
    def test_signup_duplicate_email(self, client):
        """Test signup with duplicate email."""
        # First signup
        client.post(
            "/auth/signup",
            json={"email": "test@example.com", "password": "testpassword123"}
        )
        
        # Second signup with same email
        response = client.post(
            "/auth/signup",
            json={"email": "test@example.com", "password": "testpassword123"}
        )
        
        assert response.status_code == status.HTTP_409_CONFLICT
        assert "already registered" in response.json()["detail"]
    
    def test_signup_invalid_email(self, client):
        """Test signup with invalid email."""
        response = client.post(
            "/auth/signup",
            json={"email": "invalid-email", "password": "testpassword123"}
        )
        
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY
    
    def test_login_success(self, client):
        """Test successful login."""
        # First signup
        client.post(
            "/auth/signup",
            json={"email": "test@example.com", "password": "testpassword123"}
        )
        
        # Then login
        response = client.post(
            "/auth/login",
            json={"email": "test@example.com", "password": "testpassword123"}
        )
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"
    
    def test_login_wrong_password(self, client):
        """Test login with wrong password."""
        # First signup
        client.post(
            "/auth/signup",
            json={"email": "test@example.com", "password": "testpassword123"}
        )
        
        # Then login with wrong password
        response = client.post(
            "/auth/login",
            json={"email": "test@example.com", "password": "wrongpassword"}
        )
        
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
        assert "Invalid email or password" in response.json()["detail"]
    
    def test_login_nonexistent_user(self, client):
        """Test login with nonexistent user."""
        response = client.post(
            "/auth/login",
            json={"email": "nonexistent@example.com", "password": "testpassword123"}
        )
        
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
        assert "Invalid email or password" in response.json()["detail"]
