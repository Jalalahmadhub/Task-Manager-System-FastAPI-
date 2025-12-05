from starlette.middleware.base import BaseHTTPMiddleware
from fastapi import Request, HTTPException
import asyncio

# Semaphore to allow only 5 concurrent requests
semaphore = asyncio.Semaphore(5)

class ConcurrencyLimitMiddleware(BaseHTTPMiddleware):

    async def dispatch(self, request: Request, call_next):
        # Try to acquire a slot
        if not semaphore.locked():
            async with semaphore:
                response = await call_next(request)
                return response
        else:
            # Reject request if limit reached
            raise HTTPException(
                status_code=429,
                detail="Too many concurrent requests. Try again later."
            )
