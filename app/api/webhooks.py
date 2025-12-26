"""Webhook API routes."""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.schemas import WebhookCreate, WebhookUpdate, WebhookResponse
from app.middleware.tenant_context import get_tenant_context, TenantContext
from app.domains.webhooks import WebhookService
from typing import List

router = APIRouter(prefix="/api/v1/webhooks", tags=["webhooks"])


@router.post("/", response_model=WebhookResponse)
def create_webhook(
    webhook_data: WebhookCreate,
    db: Session = Depends(get_db),
    context: TenantContext = Depends(get_tenant_context)
):
    """Create a new webhook for the tenant."""
    webhook = WebhookService.create_webhook(db, context.tenant_id, webhook_data)
    return webhook


@router.get("/", response_model=List[WebhookResponse])
def list_webhooks(
    db: Session = Depends(get_db),
    context: TenantContext = Depends(get_tenant_context)
):
    """List all webhooks for the tenant."""
    webhooks = WebhookService.get_tenant_webhooks(db, context.tenant_id)
    return webhooks


@router.get("/{webhook_id}", response_model=WebhookResponse)
def get_webhook(
    webhook_id: str,
    db: Session = Depends(get_db),
    context: TenantContext = Depends(get_tenant_context)
):
    """Get webhook by ID."""
    webhook = WebhookService.get_webhook(db, webhook_id, context.tenant_id)
    if not webhook:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Webhook not found"
        )
    
    return webhook


@router.put("/{webhook_id}", response_model=WebhookResponse)
def update_webhook(
    webhook_id: str,
    webhook_data: WebhookUpdate,
    db: Session = Depends(get_db),
    context: TenantContext = Depends(get_tenant_context)
):
    """Update webhook."""
    webhook = WebhookService.update_webhook(db, webhook_id, context.tenant_id, webhook_data)
    if not webhook:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Webhook not found"
        )
    
    return webhook


@router.delete("/{webhook_id}")
def delete_webhook(
    webhook_id: str,
    db: Session = Depends(get_db),
    context: TenantContext = Depends(get_tenant_context)
):
    """Delete (soft delete) a webhook."""
    success = WebhookService.delete_webhook(db, webhook_id, context.tenant_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Webhook not found"
        )
    
    return {"message": "Webhook deleted successfully"}


@router.post("/{webhook_id}/regenerate-secret")
def regenerate_webhook_secret(
    webhook_id: str,
    db: Session = Depends(get_db),
    context: TenantContext = Depends(get_tenant_context)
):
    """Regenerate webhook secret."""
    secret = WebhookService.regenerate_secret(db, webhook_id, context.tenant_id)
    if not secret:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Webhook not found"
        )
    
    return {"secret": secret}
