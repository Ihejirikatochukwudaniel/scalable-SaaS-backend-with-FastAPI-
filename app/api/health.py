"""Health check and utility routes."""
from fastapi import APIRouter

router = APIRouter(tags=["health"])


@router.get("/health")
def health_check():
    """Health check endpoint."""
    return {"status": "ok"}


@router.get("/")
def root():
    """Root endpoint."""
    return {
        "name": "SaaS Backend API",
        "version": "1.0.0",
        "description": "Multi-tenant SaaS backend with FastAPI"
    }
