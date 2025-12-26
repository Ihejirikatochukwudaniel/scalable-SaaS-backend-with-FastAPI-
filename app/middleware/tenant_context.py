"""Tenant context and dependency injection."""
from typing import Optional
from fastapi import Depends, HTTPException, status, Request
from app.core.security import decode_token


class TenantContext:
    """Tenant context holder."""
    
    def __init__(self, tenant_id: str, user_id: str, email: str):
        self.tenant_id = tenant_id
        self.user_id = user_id
        self.email = email


async def get_tenant_context(request: Request) -> Optional[TenantContext]:
    """
    Extract tenant context from request.
    Sets tenant_id in request state for database queries.
    """
    # Get authorization header
    auth_header = request.headers.get("Authorization")
    if not auth_header or not auth_header.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing or invalid authorization header",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    token = auth_header.split(" ")[1]
    token_data = decode_token(token)
    
    if not token_data:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Create and store context
    context = TenantContext(
        tenant_id=token_data.tenant_id,
        user_id=token_data.sub,
        email=token_data.email
    )
    
    # Store in request state for middleware access
    request.state.tenant_context = context
    
    return context
