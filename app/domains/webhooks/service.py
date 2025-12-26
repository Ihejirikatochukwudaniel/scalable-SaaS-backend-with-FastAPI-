"""Webhooks domain service."""
from sqlalchemy.orm import Session
from app.models import WebhookModel
from app.core.schemas import WebhookCreate, WebhookUpdate
from typing import Optional, List
import uuid
import json
import secrets


class WebhookService:
    """Service for webhook operations."""
    
    @staticmethod
    def create_webhook(db: Session, tenant_id: str, webhook_data: WebhookCreate) -> WebhookModel:
        """Create a webhook for a tenant."""
        webhook = WebhookModel(
            id=str(uuid.uuid4()),
            tenant_id=tenant_id,
            name=webhook_data.name,
            url=webhook_data.url,
            secret=secrets.token_urlsafe(32),
            events=json.dumps(webhook_data.events)
        )
        db.add(webhook)
        db.commit()
        db.refresh(webhook)
        return webhook
    
    @staticmethod
    def get_webhook(db: Session, webhook_id: str, tenant_id: str) -> Optional[WebhookModel]:
        """Get webhook by ID."""
        return db.query(WebhookModel).filter(
            WebhookModel.id == webhook_id,
            WebhookModel.tenant_id == tenant_id
        ).first()
    
    @staticmethod
    def get_tenant_webhooks(db: Session, tenant_id: str) -> List[WebhookModel]:
        """Get all webhooks for a tenant."""
        return db.query(WebhookModel).filter(
            WebhookModel.tenant_id == tenant_id,
            WebhookModel.is_active == True
        ).all()
    
    @staticmethod
    def get_webhooks_by_event(db: Session, tenant_id: str, event: str) -> List[WebhookModel]:
        """Get webhooks subscribed to a specific event."""
        webhooks = WebhookService.get_tenant_webhooks(db, tenant_id)
        result = []
        
        for webhook in webhooks:
            events = json.loads(webhook.events)
            if event in events:
                result.append(webhook)
        
        return result
    
    @staticmethod
    def update_webhook(db: Session, webhook_id: str, tenant_id: str, webhook_data: WebhookUpdate) -> Optional[WebhookModel]:
        """Update webhook."""
        webhook = WebhookService.get_webhook(db, webhook_id, tenant_id)
        if not webhook:
            return None
        
        update_data = webhook_data.dict(exclude_unset=True)
        
        # Handle events separately since it needs JSON encoding
        if "events" in update_data:
            update_data["events"] = json.dumps(update_data["events"])
        
        for field, value in update_data.items():
            setattr(webhook, field, value)
        
        db.commit()
        db.refresh(webhook)
        return webhook
    
    @staticmethod
    def delete_webhook(db: Session, webhook_id: str, tenant_id: str) -> bool:
        """Soft delete webhook."""
        webhook = WebhookService.get_webhook(db, webhook_id, tenant_id)
        if not webhook:
            return False
        
        webhook.is_active = False
        db.commit()
        return True
    
    @staticmethod
    def regenerate_secret(db: Session, webhook_id: str, tenant_id: str) -> Optional[str]:
        """Regenerate webhook secret."""
        webhook = WebhookService.get_webhook(db, webhook_id, tenant_id)
        if not webhook:
            return None
        
        webhook.secret = secrets.token_urlsafe(32)
        db.commit()
        return webhook.secret
