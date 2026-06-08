# app/middleware/logging_middleware.py - Request Logging Middleware
# Logs every incoming request and outgoing response for monitoring

from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware
import logging, time, uuid

logger = logging.getLogger(__name__)


class RequestLoggingMiddleware(BaseHTTPMiddleware):
    """
    Middleware that logs all HTTP requests and responses.
    
    This runs for EVERY request, before and after the endpoint handler.
    Useful for:
    - Performance monitoring (how long did this request take?)
    - Debugging (what requests are coming in?)
    - Security auditing (who is calling what?)
    """
    async def dispatch(self, request: Request, call_next):
        # Generate unique ID for this request (for log correlation)
        request_id = str(uuid.uuid4())[:8]
        start_time = time.time()
        
        # Log incoming request
        logger.info(
            f"[{request_id}] → {request.method} {request.url.path} "
            f"from {request.client.host if request.client else 'unknown'}"
        )
        
        # Process the request
        response = await call_next(request)
        
        # Calculate processing time
        duration_ms = round((time.time() - start_time) * 1000, 2)
        
        # Log the response
        level = logging.WARNING if response.status_code >= 400 else logging.INFO
        logger.log(
            level,
            f"[{request_id}] ← {response.status_code} {request.method} "
            f"{request.url.path} ({duration_ms}ms)"
        )
        
        # Add request ID to response headers (useful for debugging)
        response.headers["X-Request-ID"] = request_id
        response.headers["X-Process-Time"] = str(duration_ms)
        
        return response
