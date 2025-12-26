"""User API routes."""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.schemas import UserCreate, UserUpdate, UserResponse
from app.middleware.tenant_context import get_tenant_context, TenantContext
from app.domains.users import UserService
from typing import List

router = APIRouter(prefix="/api/v1/users", tags=["users"])


@router.post("/", response_model=UserResponse)
def create_user(
    user_data: UserCreate,
    db: Session = Depends(get_db),
    context: TenantContext = Depends(get_tenant_context)
):
    """Create a new user in the tenant."""
    # Check if user already exists
    existing = UserService.get_user_by_email(db, user_data.email, context.tenant_id)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User with this email already exists"
        )
    
    user = UserService.create_user(db, context.tenant_id, user_data)
    return user


@router.get("/", response_model=List[UserResponse])
def list_users(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    context: TenantContext = Depends(get_tenant_context)
):
    """List all users in the tenant."""
    users = UserService.get_tenant_users(db, context.tenant_id, skip, limit)
    return users


@router.get("/me", response_model=UserResponse)
def get_current_user(
    db: Session = Depends(get_db),
    context: TenantContext = Depends(get_tenant_context)
):
    """Get current authenticated user."""
    user = UserService.get_user_by_id(db, context.user_id, context.tenant_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    return user


@router.get("/{user_id}", response_model=UserResponse)
def get_user(
    user_id: str,
    db: Session = Depends(get_db),
    context: TenantContext = Depends(get_tenant_context)
):
    """Get user by ID (within tenant)."""
    user = UserService.get_user_by_id(db, user_id, context.tenant_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    return user


@router.put("/{user_id}", response_model=UserResponse)
def update_user(
    user_id: str,
    user_data: UserUpdate,
    db: Session = Depends(get_db),
    context: TenantContext = Depends(get_tenant_context)
):
    """Update user details."""
    user = UserService.update_user(db, user_id, context.tenant_id, user_data)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    return user


@router.delete("/{user_id}")
def delete_user(
    user_id: str,
    db: Session = Depends(get_db),
    context: TenantContext = Depends(get_tenant_context)
):
    """Delete (soft delete) a user."""
    success = UserService.delete_user(db, user_id, context.tenant_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    return {"message": "User deleted successfully"}
