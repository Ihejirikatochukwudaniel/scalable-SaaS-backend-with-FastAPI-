"""Schemas for request/response validation."""
from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import datetime


# Auth Schemas
class UserLoginRequest(BaseModel):
    """User login request."""
    email: str
    password: str


class TokenResponse(BaseModel):
    """Token response."""
    access_token: str
    token_type: str = "bearer"
    user_id: str
    tenant_id: str


# Tenant Schemas
class TenantCreate(BaseModel):
    """Create tenant request."""
    name: str
    slug: str
    description: Optional[str] = None


class TenantUpdate(BaseModel):
    """Update tenant request."""
    name: Optional[str] = None
    description: Optional[str] = None
    is_active: Optional[bool] = None


class TenantResponse(BaseModel):
    """Tenant response."""
    id: str
    name: str
    slug: str
    description: Optional[str]
    is_active: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# User Schemas
class UserCreate(BaseModel):
    """Create user request."""
    email: str
    username: str
    password: str


class UserUpdate(BaseModel):
    """Update user request."""
    username: Optional[str] = None
    email: Optional[str] = None
    is_active: Optional[bool] = None


class UserResponse(BaseModel):
    """User response."""
    id: str
    tenant_id: str
    email: str
    username: str
    is_active: bool
    is_superuser: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# Subscription Schemas
class SubscriptionCreate(BaseModel):
    """Create subscription request."""
    plan: str = "free"
    price_per_month: float = 0.0


class SubscriptionUpdate(BaseModel):
    """Update subscription request."""
    plan: Optional[str] = None
    is_active: Optional[bool] = None
    max_users: Optional[int] = None
    max_projects: Optional[int] = None
    max_api_requests: Optional[int] = None


class SubscriptionResponse(BaseModel):
    """Subscription response."""
    id: str
    tenant_id: str
    plan: str
    is_active: bool
    price_per_month: float
    max_users: int
    max_projects: int
    max_api_requests: int
    features: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# Webhook Schemas
class WebhookCreate(BaseModel):
    """Create webhook request."""
    name: str
    url: str
    events: List[str] = []


class WebhookUpdate(BaseModel):
    """Update webhook request."""
    name: Optional[str] = None
    url: Optional[str] = None
    is_active: Optional[bool] = None
    events: Optional[List[str]] = None


class WebhookResponse(BaseModel):
    """Webhook response."""
    id: str
    tenant_id: str
    name: str
    url: str
    events: str
    is_active: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
