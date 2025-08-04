import time

from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware

import logging

logger = logging.getLogger(__name__)


class LoggingMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        start_time = time.time()

        logger.info(
            f"Request: {request.method} {request.url.path} - "
            f"Client: {request.client.host if request.client else 'unknown'}"
        )

        response = await call_next(request)

        process_time = time.time() - start_time

        logger.info(
            f"Response: {response.status_code} - "
            f"Process Time: {process_time:.4f}s - "
            f"Path: {request.url.path}"
        )

        response.headers["X-Process-Time"] = str(process_time)

        return response
