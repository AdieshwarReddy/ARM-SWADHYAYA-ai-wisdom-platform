"""In-memory sliding-window rate limiter for abuse protection without external dependencies."""

from __future__ import annotations

import threading
import time
from collections import defaultdict, deque


class SlidingWindowRateLimiter:
    """Thread-safe per-session sliding-window request rate limiter."""

    def __init__(
        self,
        max_requests: int = 20,
        window_seconds: float = 60.0,
        max_tracked_keys: int = 4096,
    ) -> None:
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self.max_tracked_keys = max_tracked_keys
        self._hits: dict[str, deque[float]] = defaultdict(deque)
        self._lock = threading.Lock()

    def allow_request(self, key: str, now: float | None = None) -> tuple[bool, float]:
        """Return (allowed, retry_after_seconds) for the given session key."""
        ts = now if now is not None else time.monotonic()
        cutoff = ts - self.window_seconds
        with self._lock:
            if len(self._hits) > self.max_tracked_keys:
                stale = [
                    k for k, dq in self._hits.items() if not dq or dq[-1] <= cutoff
                ]
                for k in stale:
                    del self._hits[k]
            q = self._hits[key]
            while q and q[0] <= cutoff:
                q.popleft()
            if len(q) >= self.max_requests:
                retry_after = max(0.1, round(self.window_seconds - (ts - q[0]), 2))
                return False, retry_after
            q.append(ts)
            return True, 0.0

