"""Subscription/Billing API routes."""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.schemas import SubscriptionResponse, SubscriptionUpdate
from app.middleware.tenant_context import get_tenant_context, TenantContext
from app.domains.billing import BillingService

router = APIRouter(prefix="/api/v1/subscriptions", tags=["subscriptions"])


@router.get("/me", response_model=SubscriptionResponse)
def get_current_subscription(
    db: Session = Depends(get_db),
    context: TenantContext = Depends(get_tenant_context)
):
    """Get current tenant's subscription."""
    subscription = BillingService.get_subscription(db, context.tenant_id)
    if not subscription:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No subscription found for tenant"
        )
    
    return subscription


@router.put("/me", response_model=SubscriptionResponse)
def update_subscription(
    sub_data: SubscriptionUpdate,
    db: Session = Depends(get_db),
    context: TenantContext = Depends(get_tenant_context)
):
    """Update subscription (e.g., upgrade plan)."""
    subscription = BillingService.get_subscription(db, context.tenant_id)
    if not subscription:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No subscription found for tenant"
        )
    
    if sub_data.plan:
        subscription = BillingService.upgrade_plan(db, context.tenant_id, sub_data.plan)
    
    return subscription


@router.get("/me/features/{feature}")
def check_feature_access(
    feature: str,
    db: Session = Depends(get_db),
    context: TenantContext = Depends(get_tenant_context)
):
    """Check if tenant has access to a feature."""
    has_access = BillingService.check_feature_access(db, context.tenant_id, feature)
    return {
        "feature": feature,
        "has_access": has_access
    }


@router.get("/me/limits")
def get_plan_limits(
    db: Session = Depends(get_db),
    context: TenantContext = Depends(get_tenant_context)
):
    """Get plan limits for the tenant."""
    limits = BillingService.get_plan_limits(db, context.tenant_id)
    if not limits:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No subscription found for tenant"
        )
    
    return limits
