"""Middleware for request/response handling."""
from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import Response
import logging
from typing import Callable

logger = logging.getLogger(__name__)


class TenantInjectionMiddleware(BaseHTTPMiddleware):
    """
    Middleware to inject tenant context into request state.
    Enables tenant-aware database queries throughout the application.
    """
    
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        """Process request and inject tenant context."""
        # Extract tenant from auth header if available
        auth_header = request.headers.get("Authorization", "")
        
        if auth_header.startswith("Bearer "):
            from app.core.security import decode_token
            token = auth_header.split(" ")[1]
            token_data = decode_token(token)
            
            if token_data:
                # Store tenant_id in request state for database operations
                request.state.tenant_id = token_data.tenant_id
                request.state.user_id = token_data.sub
        
        response = await call_next(request)
        return response


class LoggingMiddleware(BaseHTTPMiddleware):
    """Middleware for request/response logging."""
    
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        """Log request and response."""
        # Log request
        logger.info(f"{request.method} {request.url.path}")
        
        response = await call_next(request)
        
        # Log response
        logger.info(f"Response status: {response.status_code}")
        
        return response
