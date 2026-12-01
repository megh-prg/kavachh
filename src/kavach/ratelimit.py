"""Small in-memory rate limiter (per client IP, sliding window).

Good enough for a single free-tier instance; it resets on restart.
"""

from __future__ import annotations

import os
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
    # Render sits behind Cloudflare, which overwrites CF-Connecting-IP with the real address.
    # X-Forwarded-For is only a fallback: its first entry is whatever the client sent, so
    # trusting it alone let anyone skip the limits by changing the header.
    cf = request.headers.get("cf-connecting-ip")
    if cf:
        return cf.strip()
    forwarded = request.headers.get("x-forwarded-for")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.client.host if request.client else "unknown"


def limit(limiter: RateLimiter):
    # KAVACH_RATE_LIMITS=0 turns limits off, for local load tests only.
    enabled = os.getenv("KAVACH_RATE_LIMITS", "1") != "0"

    def dependency(request: Request) -> None:
        if enabled and not limiter.check(client_ip(request)):
            raise HTTPException(status_code=429, detail="Too many requests, please wait a minute.")

    return dependency
