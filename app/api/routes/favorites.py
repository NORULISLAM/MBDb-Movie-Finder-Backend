from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

import app.services.tmdb as tmdb
from app.api.deps import get_current_user
from app.db.models import Favorite, User
from app.db.session import get_db

router = APIRouter(prefix="/favorites", tags=["favorites"])


@router.get("")
async def list_favorites(
    user: User = Depends(get_current_user), 
    db: Session = Depends(get_db)
):
    """Get user's favorite movies with full details."""
    favorites = db.query(Favorite).filter(Favorite.user_id == user.id).all()
    
    # Fetch detailed movie information for each favorite
    items = []
    for favorite in favorites:
        try:
            movie_detail = await tmdb.get_movie_detail(favorite.movie_id)
            items.append(movie_detail)
        except HTTPException:
            # Skip movies that can't be fetched from TMDB
            continue
    
    return {"items": items}


@router.post("/{movie_id}", status_code=201)
def add_favorite(
    movie_id: str, 
    user: User = Depends(get_current_user), 
    db: Session = Depends(get_db)
):
    """Add a movie to user's favorites."""
    # Check if already favorited (idempotent)
    existing_favorite = db.query(Favorite).filter(
        Favorite.user_id == user.id,
        Favorite.movie_id == movie_id
    ).first()
    
    if existing_favorite:
        return {"ok": True, "message": "Movie already in favorites"}
    
    # Add new favorite
    favorite = Favorite(user_id=user.id, movie_id=movie_id)
    db.add(favorite)
    db.commit()
    
    return {"ok": True, "message": "Movie added to favorites"}


@router.delete("/{movie_id}")
def remove_favorite(
    movie_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Remove a movie from user's favorites."""
    favorite = db.query(Favorite).filter(
        Favorite.user_id == user.id,
        Favorite.movie_id == movie_id
    ).first()
    
    if not favorite:
        raise HTTPException(status_code=404, detail="Favorite not found")
    
    db.delete(favorite)
    db.commit()
    
    return {"ok": True, "message": "Movie removed from favorites"}
