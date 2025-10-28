from fastapi import FastAPI
from app.api.routes import movies, favorites, auth

# Create FastAPI application
app = FastAPI(
    title="Movies API",
    description="A production-grade Movies API with authentication and favorites",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Include routers
app.include_router(auth.router)
app.include_router(movies.router)
app.include_router(favorites.router)


@app.get("/healthz")
def health_check():
    """Health check endpoint."""
    return {"ok": True, "status": "healthy"}


@app.get("/")
def root():
    """Root endpoint with API information."""
    return {
        "message": "Movies API",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/healthz"
    }
