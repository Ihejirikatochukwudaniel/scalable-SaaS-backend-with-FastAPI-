"""Tenant domain service."""
from sqlalchemy.orm import Session
from sqlalchemy import and_
from app.models import TenantModel
from app.core.schemas import TenantCreate, TenantUpdate
from typing import Optional, List
import uuid


class TenantService:
    """Service for tenant operations."""
    
    @staticmethod
    def create_tenant(db: Session, tenant_data: TenantCreate) -> TenantModel:
        """Create a new tenant."""
        tenant = TenantModel(
            id=str(uuid.uuid4()),
            name=tenant_data.name,
            slug=tenant_data.slug,
            description=tenant_data.description
        )
        db.add(tenant)
        db.commit()
        db.refresh(tenant)
        return tenant
    
    @staticmethod
    def get_tenant_by_id(db: Session, tenant_id: str) -> Optional[TenantModel]:
        """Get tenant by ID."""
        return db.query(TenantModel).filter(TenantModel.id == tenant_id).first()
    
    @staticmethod
    def get_tenant_by_slug(db: Session, slug: str) -> Optional[TenantModel]:
        """Get tenant by slug."""
        return db.query(TenantModel).filter(TenantModel.slug == slug).first()
    
    @staticmethod
    def get_all_tenants(db: Session, skip: int = 0, limit: int = 100) -> List[TenantModel]:
        """Get all active tenants."""
        return db.query(TenantModel).filter(
            TenantModel.is_active == True
        ).offset(skip).limit(limit).all()
    
    @staticmethod
    def update_tenant(db: Session, tenant_id: str, tenant_data: TenantUpdate) -> Optional[TenantModel]:
        """Update tenant."""
        tenant = TenantService.get_tenant_by_id(db, tenant_id)
        if not tenant:
            return None
        
        update_data = tenant_data.dict(exclude_unset=True)
        for field, value in update_data.items():
            setattr(tenant, field, value)
        
        db.commit()
        db.refresh(tenant)
        return tenant
    
    @staticmethod
    def delete_tenant(db: Session, tenant_id: str) -> bool:
        """Soft delete tenant."""
        tenant = TenantService.get_tenant_by_id(db, tenant_id)
        if not tenant:
            return False
        
        tenant.is_active = False
        db.commit()
        return True
