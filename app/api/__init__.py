"""API router initialization."""
from fastapi import APIRouter
from app.api import auth, tenants, users, subscriptions, webhooks, health

# Create main router
api_router = APIRouter()

# Include routers
api_router.include_router(health.router)
api_router.include_router(auth.router)
api_router.include_router(tenants.router)
api_router.include_router(users.router)
api_router.include_router(subscriptions.router)
api_router.include_router(webhooks.router)
