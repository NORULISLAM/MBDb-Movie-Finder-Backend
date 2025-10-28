from sqlalchemy import String, Integer, ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.db.session import Base


class User(Base):
    """User model for authentication."""
    __tablename__ = "users"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    password_hash: Mapped[str] = mapped_column(String(255))
    
    # Relationships
    favorites: Mapped[list["Favorite"]] = relationship(
        back_populates="user", 
        cascade="all,delete"
    )


class Favorite(Base):
    """Favorite movie model - user-scoped favorites."""
    __tablename__ = "favorites"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    movie_id: Mapped[str] = mapped_column(String(50))
    
    # Relationships
    user: Mapped[User] = relationship(back_populates="favorites")
    
    # Ensure unique constraint per user-movie pair
    __table_args__ = (
        UniqueConstraint("user_id", "movie_id", name="uq_user_movie"),
    )
