from starlette.middleware.base import BaseHTTPMiddleware
from fastapi import Request, HTTPException
from starlette.responses import JSONResponse
import time

# Rate limit config
REQUEST_LIMIT = 5
TIME_WINDOW = 10
request_times = []

class RateLimitMiddleware(BaseHTTPMiddleware):

    async def dispatch(self, request: Request, call_next):
        global request_times
        now = time.time()

        # Remove old timestamps
        request_times = [t for t in request_times if now - t < TIME_WINDOW]

        # Check limit
        if len(request_times) >= REQUEST_LIMIT:
            # Return a proper response instead of raising HTTPException
            return JSONResponse(
                status_code=429,
                content={"detail": "Rate limit exceeded. Try again later."}
            )

        # Record timestamp
        request_times.append(now)

        # Continue processing
        response = await call_next(request)
        return response
