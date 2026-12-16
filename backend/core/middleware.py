"""
FastAPI middleware: request logging, CORS.
"""

import logging
import time
from fastapi import Request
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware

logger = logging.getLogger(__name__)


class LoggingMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        start = time.perf_counter()
        try:
            response = await call_next(request)
            duration_ms = (time.perf_counter() - start) * 1000
            logger.info(
                "%s %s → %d (%.1fms)",
                request.method, request.url.path,
                response.status_code, duration_ms
            )
            return response
        except Exception as exc:
            duration_ms = (time.perf_counter() - start) * 1000
            logger.error("Unhandled error: %s (%.1fms)", exc, duration_ms)
            return JSONResponse(
                status_code=500,
                content={"success": False, "error": "Internal server error", "detail": str(exc)},
            )
