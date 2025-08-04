import time

from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse


class RateLimitMiddleware(BaseHTTPMiddleware):

    def __init__(self, app, requests_per_minute: int = 60):
        super().__init__(app)
        self.requests_per_minute = requests_per_minute
        self.requests = {}

    async def dispatch(self, request: Request, call_next):
        client_ip = request.client.host if request.client else "unknown"
        current_time = time.time()

        self.requests = {
            ip: timestamps for ip, timestamps in self.requests.items()
            if any(current_time - ts < 60 for ts in timestamps)
        }

        if client_ip in self.requests:
            recent_requests = [
                ts for ts in self.requests[client_ip]
                if current_time - ts < 60
            ]

            if len(recent_requests) >= self.requests_per_minute:
                return JSONResponse(
                    status_code=429,
                    content={
                        "detail": "Too many requests",
                        "error_code": "RATE_LIMIT_EXCEEDED"
                    }
                )

            self.requests[client_ip].append(current_time)
        else:
            self.requests[client_ip] = [current_time]

        response = await call_next(request)
        return response
