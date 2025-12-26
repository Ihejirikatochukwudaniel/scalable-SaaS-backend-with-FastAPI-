"""Billing/Subscription domain service."""
from sqlalchemy.orm import Session
from app.models import SubscriptionModel, PlanEnum
from app.core.schemas import SubscriptionCreate, SubscriptionUpdate
from typing import Optional, Dict
import uuid
import json


# Default plan configurations
PLAN_CONFIG: Dict[str, Dict] = {
    PlanEnum.FREE.value: {
        "price_per_month": 0.0,
        "max_users": 1,
        "max_projects": 1,
        "max_api_requests": 1000,
        "features": ["basic_api", "limited_support"]
    },
    PlanEnum.PRO.value: {
        "price_per_month": 29.0,
        "max_users": 5,
        "max_projects": 10,
        "max_api_requests": 50000,
        "features": ["full_api", "webhooks", "priority_support", "advanced_analytics"]
    },
    PlanEnum.ENTERPRISE.value: {
        "price_per_month": 99.0,
        "max_users": 100,
        "max_projects": 100,
        "max_api_requests": 1000000,
        "features": ["full_api", "webhooks", "priority_support", "advanced_analytics", "sso", "custom_features"]
    }
}


class BillingService:
    """Service for billing/subscription operations."""
    
    @staticmethod
    def create_subscription(db: Session, tenant_id: str, sub_data: SubscriptionCreate) -> SubscriptionModel:
        """Create a subscription for a tenant."""
        plan_config = PLAN_CONFIG.get(sub_data.plan, PLAN_CONFIG[PlanEnum.FREE.value])
        
        subscription = SubscriptionModel(
            id=str(uuid.uuid4()),
            tenant_id=tenant_id,
            plan=sub_data.plan,
            price_per_month=sub_data.price_per_month or plan_config["price_per_month"],
            max_users=plan_config["max_users"],
            max_projects=plan_config["max_projects"],
            max_api_requests=plan_config["max_api_requests"],
            features=json.dumps(plan_config["features"])
        )
        db.add(subscription)
        db.commit()
        db.refresh(subscription)
        return subscription
    
    @staticmethod
    def get_subscription(db: Session, tenant_id: str) -> Optional[SubscriptionModel]:
        """Get subscription for a tenant."""
        return db.query(SubscriptionModel).filter(
            SubscriptionModel.tenant_id == tenant_id
        ).first()
    
    @staticmethod
    def upgrade_plan(db: Session, tenant_id: str, new_plan: str) -> Optional[SubscriptionModel]:
        """Upgrade subscription plan."""
        subscription = BillingService.get_subscription(db, tenant_id)
        if not subscription:
            return None
        
        plan_config = PLAN_CONFIG.get(new_plan, PLAN_CONFIG[PlanEnum.FREE.value])
        
        subscription.plan = new_plan
        subscription.price_per_month = plan_config["price_per_month"]
        subscription.max_users = plan_config["max_users"]
        subscription.max_projects = plan_config["max_projects"]
        subscription.max_api_requests = plan_config["max_api_requests"]
        subscription.features = json.dumps(plan_config["features"])
        
        db.commit()
        db.refresh(subscription)
        return subscription
    
    @staticmethod
    def check_feature_access(db: Session, tenant_id: str, feature: str) -> bool:
        """Check if tenant has access to a feature."""
        subscription = BillingService.get_subscription(db, tenant_id)
        if not subscription:
            return False
        
        features = json.loads(subscription.features)
        return feature in features
    
    @staticmethod
    def get_plan_limits(db: Session, tenant_id: str) -> Optional[Dict]:
        """Get plan limits for a tenant."""
        subscription = BillingService.get_subscription(db, tenant_id)
        if not subscription:
            return None
        
        return {
            "max_users": subscription.max_users,
            "max_projects": subscription.max_projects,
            "max_api_requests": subscription.max_api_requests,
            "plan": subscription.plan
        }
