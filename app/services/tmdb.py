from __future__ import annotations

from typing import Dict

import httpx
from fastapi import HTTPException

from app.core.config import settings

REQUEST_TIMEOUT = 5.0

_STATUS_MAP: Dict[int, tuple[int, str]] = {
    401: (502, "TMDB authentication failed"),
    403: (502, "TMDB authentication failed"),
    404: (404, "TMDB resource not found"),
    429: (503, "TMDB rate limit exceeded"),
}


def _prepare_auth(params: dict | None) -> tuple[dict, dict]:
    """Return request headers and params with the appropriate TMDB credentials."""
    query_params = dict(params or {})
    headers: Dict[str, str] = {}

    if settings.TMDB_READ_TOKEN:
        headers["Authorization"] = f"Bearer {settings.TMDB_READ_TOKEN}"
    elif settings.TMDB_API_KEY:
        query_params["api_key"] = settings.TMDB_API_KEY
    else:
        raise HTTPException(
            status_code=500,
            detail="TMDB credentials not configured",
        )

    return headers, query_params


def _build_url(path: str) -> str:
    """Return the full TMDB URL for the provided path."""
    base = settings.TMDB_BASE_URL.rstrip("/")
    suffix = path if path.startswith("/") else f"/{path}"
    return f"{base}{suffix}"


def _raise_for_status(response: httpx.Response) -> None:
    """Raise a FastAPI HTTPException for a non-success TMDB response."""
    target_status, message = _STATUS_MAP.get(
        response.status_code,
        (502, "TMDB request failed"),
    )
    if response.status_code >= 500 and response.status_code not in _STATUS_MAP:
        target_status = 503
        message = "TMDB service unavailable"

    raise HTTPException(status_code=target_status, detail=message)


async def tmdb_get(path: str, params: dict | None = None) -> dict:
    """Make a GET request to the TMDB API with consistent error handling."""
    headers, query_params = _prepare_auth(params)
    url = _build_url(path)

    try:
        async with httpx.AsyncClient(timeout=REQUEST_TIMEOUT) as client:
            response = await client.get(url, params=query_params, headers=headers)
    except httpx.TimeoutException as exc:
        raise HTTPException(status_code=504, detail="TMDB request timed out") from exc
    except httpx.RequestError as exc:
        raise HTTPException(status_code=502, detail="Failed to reach TMDB") from exc

    if response.status_code != 200:
        _raise_for_status(response)

    return response.json()


async def search_movies(query: str | None = None) -> list[dict]:
    """Search TMDB for movies or return popular titles when no query is supplied."""
    if query:
        data = await tmdb_get("/search/movie", {"query": query})
    else:
        data = await tmdb_get("/movie/popular")

    return [
        {
            "id": movie["id"],
            "title": movie.get("title"),
            "poster_path": movie.get("poster_path"),
            "release_date": movie.get("release_date"),
        }
        for movie in data.get("results", [])
    ]


async def get_movie_detail(movie_id: str) -> dict:
    """Return the TMDB details for a single movie."""
    return await tmdb_get(f"/movie/{movie_id}")
