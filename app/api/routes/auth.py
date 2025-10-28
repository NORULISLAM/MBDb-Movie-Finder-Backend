from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, EmailStr
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.db.models import User
from app.core.security import hash_password, verify_password, create_token

router = APIRouter(prefix="/auth", tags=["auth"])


class Credentials(BaseModel):
    email: EmailStr
    password: str


@router.post("/signup", status_code=201)
def signup(body: Credentials, db: Session = Depends(get_db)):
    """Register a new user."""
    # Check if user already exists
    existing_user = db.query(User).filter(User.email == body.email).first()
    if existing_user:
        raise HTTPException(
            status_code=409, 
            detail="Email already registered"
        )
    
    # Create new user
    user = User(
        email=body.email,
        password_hash=hash_password(body.password)
    )
    db.add(user)
    db.commit()
    
    return {"ok": True, "message": "User registered successfully"}


@router.post("/login")
def login(body: Credentials, db: Session = Depends(get_db)):
    """Authenticate user and return JWT token."""
    user = db.query(User).filter(User.email == body.email).first()
    
    if not user or not verify_password(body.password, user.password_hash):
        raise HTTPException(
            status_code=401, 
            detail="Invalid email or password"
        )
    
    token = create_token(user.email)
    
    return {
        "access_token": token,
        "token_type": "bearer"
    }
