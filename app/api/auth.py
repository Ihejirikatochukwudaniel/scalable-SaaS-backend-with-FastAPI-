"""Authentication API routes."""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.schemas import UserLoginRequest, TokenResponse, UserCreate, UserResponse
from app.core.security import create_access_token
from app.domains.users import UserService
from app.domains.tenants import TenantService
from app.domains.billing import BillingService
from typing import Optional

router = APIRouter(prefix="/api/v1/auth", tags=["auth"])


@router.post("/login", response_model=TokenResponse)
def login(
    credentials: UserLoginRequest,
    db: Session = Depends(get_db),
    tenant_slug: Optional[str] = None
):
    """
    Authenticate user and return JWT token.
    
    Query parameter: tenant_slug - identifies the tenant
    """
    if not tenant_slug:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="tenant_slug query parameter is required"
        )
    
    # Get tenant
    tenant = TenantService.get_tenant_by_slug(db, tenant_slug)
    if not tenant or not tenant.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid tenant or tenant is inactive"
        )
    
    # Authenticate user
    user = UserService.authenticate_user(
        db, credentials.email, credentials.password, tenant.id
    )
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )
    
    # Create access token
    access_token = create_access_token(
        user_id=user.id,
        tenant_id=tenant.id,
        email=user.email
    )
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user_id": user.id,
        "tenant_id": tenant.id
    }


@router.post("/register", response_model=TokenResponse)
def register(
    user_data: UserCreate,
    db: Session = Depends(get_db),
    tenant_slug: Optional[str] = None
):
    """
    Register new user in a tenant and return JWT token.
    
    Query parameter: tenant_slug - identifies the tenant
    """
    if not tenant_slug:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="tenant_slug query parameter is required"
        )
    
    # Get tenant
    tenant = TenantService.get_tenant_by_slug(db, tenant_slug)
    if not tenant or not tenant.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid tenant or tenant is inactive"
        )
    
    # Check if user already exists
    existing_user = UserService.get_user_by_email(db, user_data.email, tenant.id)
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User with this email already exists"
        )
    
    # Create user
    user = UserService.create_user(db, tenant.id, user_data)
    
    # Create access token
    access_token = create_access_token(
        user_id=user.id,
        tenant_id=tenant.id,
        email=user.email
    )
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user_id": user.id,
        "tenant_id": tenant.id
    }
