import time

from fastapi import APIRouter, Request
from starlette.middleware.base import BaseHTTPMiddleware

router = APIRouter()


class LoggingMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        start = time.time()
        response = await call_next(request)
        duration = time.time() - start
        print(f"{request.method} {request.url.path} — {response.status_code} ({duration:.3f}s)")
        response.headers["X-Process-Time"] = str(round(duration, 4))
        return response


@router.get("/ping")
def ping():
    return {"status": "pong"}


@router.get("/slow")
def slow_endpoint():
    time.sleep(0.5)
    return {"message": "This was a slow endpoint"}
