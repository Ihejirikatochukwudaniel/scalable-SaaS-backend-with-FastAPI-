"""User domain service."""
from sqlalchemy.orm import Session
from sqlalchemy import and_
from app.models import UserModel
from app.core.schemas import UserCreate, UserUpdate
from app.core.security import hash_password, verify_password
from typing import Optional, List
import uuid


class UserService:
    """Service for user operations."""
    
    @staticmethod
    def create_user(db: Session, tenant_id: str, user_data: UserCreate, is_superuser: bool = False) -> UserModel:
        """Create a new user in a tenant."""
        user = UserModel(
            id=str(uuid.uuid4()),
            tenant_id=tenant_id,
            email=user_data.email,
            username=user_data.username,
            hashed_password=hash_password(user_data.password),
            is_superuser=is_superuser
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        return user
    
    @staticmethod
    def get_user_by_id(db: Session, user_id: str, tenant_id: str) -> Optional[UserModel]:
        """Get user by ID within a tenant."""
        return db.query(UserModel).filter(
            and_(UserModel.id == user_id, UserModel.tenant_id == tenant_id)
        ).first()
    
    @staticmethod
    def get_user_by_email(db: Session, email: str, tenant_id: str) -> Optional[UserModel]:
        """Get user by email within a tenant."""
        return db.query(UserModel).filter(
            and_(UserModel.email == email, UserModel.tenant_id == tenant_id)
        ).first()
    
    @staticmethod
    def authenticate_user(db: Session, email: str, password: str, tenant_id: str) -> Optional[UserModel]:
        """Authenticate user with email and password."""
        user = UserService.get_user_by_email(db, email, tenant_id)
        if not user or not verify_password(password, user.hashed_password):
            return None
        return user
    
    @staticmethod
    def get_tenant_users(db: Session, tenant_id: str, skip: int = 0, limit: int = 100) -> List[UserModel]:
        """Get all users in a tenant."""
        return db.query(UserModel).filter(
            UserModel.tenant_id == tenant_id
        ).offset(skip).limit(limit).all()
    
    @staticmethod
    def update_user(db: Session, user_id: str, tenant_id: str, user_data: UserUpdate) -> Optional[UserModel]:
        """Update user."""
        user = UserService.get_user_by_id(db, user_id, tenant_id)
        if not user:
            return None
        
        update_data = user_data.dict(exclude_unset=True)
        for field, value in update_data.items():
            setattr(user, field, value)
        
        db.commit()
        db.refresh(user)
        return user
    
    @staticmethod
    def delete_user(db: Session, user_id: str, tenant_id: str) -> bool:
        """Soft delete user."""
        user = UserService.get_user_by_id(db, user_id, tenant_id)
        if not user:
            return False
        
        user.is_active = False
        db.commit()
        return True
