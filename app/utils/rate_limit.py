"""Rate limiting utilities."""
from slowapi import Limiter
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
from fastapi import Request, status
from fastapi.responses import JSONResponse
from app.core.config import get_settings

settings = get_settings()

# Create limiter
limiter = Limiter(key_func=get_remote_address)


async def rate_limit_error_handler(request: Request, exc: RateLimitExceeded):
    """Handle rate limit exceeded errors."""
    return JSONResponse(
        status_code=status.HTTP_429_TOO_MANY_REQUESTS,
        content={
            "detail": "Rate limit exceeded. Too many requests.",
            "retry_after": exc.retry_after
        }
    )
