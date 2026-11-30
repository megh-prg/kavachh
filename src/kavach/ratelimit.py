"""Small in-memory rate limiter (per client IP, sliding window).

Good enough for a single free-tier instance; it resets on restart.
"""

from __future__ import annotations

import time
from collections import defaultdict, deque

from fastapi import HTTPException, Request


class RateLimiter:
    def __init__(self, limit: int, window_seconds: float):
        self.limit = limit
        self.window = window_seconds
        self._hits: dict[str, deque[float]] = defaultdict(deque)

    def check(self, key: str, now: float | None = None) -> bool:
        now = time.monotonic() if now is None else now
        hits = self._hits[key]
        while hits and now - hits[0] > self.window:
            hits.popleft()
        if len(hits) >= self.limit:
            return False
        hits.append(now)
        return True


def client_ip(request: Request) -> str:
    # Render sits behind a proxy; the first X-Forwarded-For entry is the client.
    forwarded = request.headers.get("x-forwarded-for")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.client.host if request.client else "unknown"


def limit(limiter: RateLimiter):
    def dependency(request: Request) -> None:
        if not limiter.check(client_ip(request)):
            raise HTTPException(status_code=429, detail="Too many requests, please wait a minute.")

    return dependency
