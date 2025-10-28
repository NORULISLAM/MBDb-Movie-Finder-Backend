from fastapi import APIRouter, Query, HTTPException
import app.services.tmdb as tmdb

router = APIRouter(prefix="/movies", tags=["movies"])


@router.get("")
async def list_movies(search: str | None = Query(default=None)):
    """Get movies - either search results or popular movies."""
    try:
        movies = await tmdb.search_movies(search)
        return {"items": movies}
    except HTTPException:
        raise
    except Exception:
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/{movie_id}")
async def get_movie(movie_id: str):
    """Get detailed information for a specific movie."""
    try:
        movie = await tmdb.get_movie_detail(movie_id)
        return movie
    except HTTPException:
        raise
    except Exception:
        raise HTTPException(status_code=500, detail="Internal server error")
