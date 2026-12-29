"""Lightweight in-memory rate limiting and bounded concurrency primitives."""

from __future__ import annotations

import asyncio
import time
import weakref
from collections import defaultdict, deque

from fastapi import HTTPException, Request, status

from app.core.config import get_settings


class SlidingWindowRateLimiter:
    """Bounded in-memory per-key sliding-window rate limiter."""

    def __init__(self, max_requests: int = 60, window_seconds: int = 60) -> None:
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self._hits: dict[str, deque[float]] = defaultdict(deque)
        self._locks: weakref.WeakKeyDictionary[asyncio.AbstractEventLoop, asyncio.Lock] = (
            weakref.WeakKeyDictionary()
        )

    def _get_lock(self) -> asyncio.Lock:
        loop = asyncio.get_running_loop()
        lock = self._locks.get(loop)
        if lock is None:
            lock = asyncio.Lock()
            self._locks[loop] = lock
        return lock

    async def check(self, key: str) -> None:
        now = time.monotonic()
        cutoff = now - self.window_seconds
        async with self._get_lock():
            q = self._hits[key]
            while q and q[0] < cutoff:
                q.popleft()
            if len(q) >= self.max_requests:
                raise HTTPException(
                    status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                    detail="Rate limit exceeded. Please wait before retrying.",
                )
            q.append(now)
            # Evict stale keys periodically to bound memory
            if len(self._hits) > 2000:
                stale = [k for k, vals in self._hits.items() if not vals or vals[-1] < cutoff]
                for k in stale:
                    del self._hits[k]


_limiter: SlidingWindowRateLimiter | None = None
_processing_semaphores: weakref.WeakKeyDictionary[
    asyncio.AbstractEventLoop, asyncio.Semaphore
] = weakref.WeakKeyDictionary()


def get_rate_limiter() -> SlidingWindowRateLimiter:
    global _limiter
    if _limiter is None:
        settings = get_settings()
        _limiter = SlidingWindowRateLimiter(
            max_requests=settings.RATE_LIMIT_REQUESTS_PER_MINUTE,
            window_seconds=60,
        )
    return _limiter


def get_processing_semaphore() -> asyncio.Semaphore:
    """Return the per-event-loop bounded concurrency semaphore for heavy document tasks."""
    loop = asyncio.get_running_loop()
    sem = _processing_semaphores.get(loop)
    if sem is None:
        settings = get_settings()
        sem = asyncio.Semaphore(settings.MAX_CONCURRENT_PROCESSING)
        _processing_semaphores[loop] = sem
    return sem


async def enforce_rate_limit(request: Request) -> None:
    """FastAPI dependency enforcing per-client rate limiting (proxy-aware)."""
    forwarded_for = request.headers.get("x-forwarded-for", "")
    client_ip = (
        forwarded_for.split(",")[0].strip()
        if forwarded_for.strip()
        else (request.client.host if request.client else "unknown")
    )
    visitor_id = request.headers.get("x-visitor-id", "").strip()
    key = f"{client_ip}:{visitor_id}" if visitor_id else client_ip
    await get_rate_limiter().check(key)
