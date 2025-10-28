import pytest
from unittest.mock import patch, AsyncMock
from fastapi import status


class TestMoviesEndpoints:
    """Test movie-related endpoints."""
    
    @patch("app.services.tmdb.search_movies", new_callable=AsyncMock)
    def test_search_movies_success(self, mock_search, client):
        """Test successful movie search."""
        mock_search.return_value = [
            {
                "id": 603,
                "title": "The Matrix",
                "poster_path": "/f89U3ADr1oiB1s9GkdPOEpXUk5H.jpg",
                "release_date": "1999-03-30"
            }
        ]
        
        response = client.get("/movies?search=matrix")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "items" in data
        assert len(data["items"]) == 1
        assert data["items"][0]["title"] == "The Matrix"
    
    @patch("app.services.tmdb.search_movies", new_callable=AsyncMock)
    def test_get_popular_movies(self, mock_search, client):
        """Test getting popular movies when no search query."""
        mock_search.return_value = [
            {
                "id": 550,
                "title": "Fight Club",
                "poster_path": "/pB8BM7pdSp6B6Ih7QZ4DrQ3PmJK.jpg",
                "release_date": "1999-10-15"
            }
        ]
        
        response = client.get("/movies")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "items" in data
        assert len(data["items"]) == 1
        assert data["items"][0]["title"] == "Fight Club"
    
    @patch("app.services.tmdb.get_movie_detail", new_callable=AsyncMock)
    def test_get_movie_detail_success(self, mock_detail, client):
        """Test getting movie detail."""
        mock_detail.return_value = {
            "id": 603,
            "title": "The Matrix",
            "overview": "A computer hacker learns about the true nature of reality...",
            "poster_path": "/f89U3ADr1oiB1s9GkdPOEpXUk5H.jpg",
            "release_date": "1999-03-30",
            "vote_average": 8.2,
            "runtime": 136
        }
        
        response = client.get("/movies/603")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["id"] == 603
        assert data["title"] == "The Matrix"
        assert "overview" in data
    
    @patch("app.services.tmdb.get_movie_detail", new_callable=AsyncMock)
    def test_get_movie_detail_not_found(self, mock_detail, client):
        """Test getting movie detail for non-existent movie."""
        mock_detail.side_effect = Exception("Movie not found")
        
        response = client.get("/movies/999999")
        
        assert response.status_code == status.HTTP_500_INTERNAL_SERVER_ERROR
    
    @patch("app.services.tmdb.search_movies", new_callable=AsyncMock)
    def test_search_movies_tmdb_error(self, mock_search, client):
        """Test handling TMDB API errors."""
        from fastapi import HTTPException
        mock_search.side_effect = HTTPException(status_code=502, detail="TMDB error")
        
        response = client.get("/movies?search=matrix")
        
        assert response.status_code == status.HTTP_502_BAD_GATEWAY
