import time
from collections import defaultdict, deque
from threading import Lock

from fastapi import HTTPException, Request, status

from app.core.config import settings


class RateLimiter:
    """Sliding-window in-memory rate limiter (per IP)."""

    def __init__(self, max_requests: int, window_seconds: int) -> None:
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self._store: dict[str, deque] = defaultdict(deque)
        self._lock = Lock()

    def is_allowed(self, key: str) -> bool:
        now = time.time()
        cutoff = now - self.window_seconds

        with self._lock:
            q = self._store[key]
            # Evict timestamps outside the window
            while q and q[0] < cutoff:
                q.popleft()

            if len(q) >= self.max_requests:
                return False

            q.append(now)
            return True


_limiter = RateLimiter(
    max_requests=settings.RATE_LIMIT_REQUESTS,
    window_seconds=settings.RATE_LIMIT_WINDOW_SECONDS,
)


def check_rate_limit(request: Request) -> None:
    """FastAPI dependency that enforces rate limiting by client IP."""
    client_ip = request.client.host if request.client else "unknown"
    if not _limiter.is_allowed(client_ip):
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=(
                f"Rate limit exceeded: max {settings.RATE_LIMIT_REQUESTS} "
                f"requests per {settings.RATE_LIMIT_WINDOW_SECONDS // 60} minute(s)."
            ),
            headers={"Retry-After": str(settings.RATE_LIMIT_WINDOW_SECONDS)},
        )
