"""Scalability & resilience primitives: public TTL cache, circuit breaker, and concurrency guard."""

from __future__ import annotations

import threading
import time
from collections import OrderedDict
from dataclasses import dataclass, field
from typing import Any, Optional


class PublicTTLCache:
    """Thread-safe bounded LRU+TTL cache strictly for public non-personal scripture data."""

    def __init__(self, max_items: int = 512, ttl_seconds: float = 300.0) -> None:
        self.max_items = max_items
        self.ttl_seconds = ttl_seconds
        self._store: OrderedDict[str, tuple[float, Any]] = OrderedDict()
        self._lock = threading.Lock()
        self.hits = 0
        self.misses = 0

    def get(self, key: str, now: Optional[float] = None) -> Optional[Any]:
        ts = now if now is not None else time.monotonic()
        with self._lock:
            item = self._store.get(key)
            if item is None:
                self.misses += 1
                return None
            expires_at, val = item
            if ts >= expires_at:
                del self._store[key]
                self.misses += 1
                return None
            self._store.move_to_end(key)
            self.hits += 1
            return val

    def set(self, key: str, value: Any, now: Optional[float] = None) -> None:
        ts = now if now is not None else time.monotonic()
        with self._lock:
            self._store[key] = (ts + self.ttl_seconds, value)
            self._store.move_to_end(key)
            while len(self._store) > self.max_items:
                self._store.popitem(last=False)


@dataclass
class CircuitBreaker:
    """Thread-safe breaker protecting guidance inference from cascading overload failures."""

    failure_threshold: int = 3
    recovery_timeout_seconds: float = 30.0
    state: str = "closed"  # "closed" | "open" | "half_open"
    consecutive_failures: int = 0
    opened_at: float = 0.0
    _lock: threading.Lock = field(default_factory=threading.Lock, init=False, repr=False)

    def allow(self, now: Optional[float] = None) -> bool:
        ts = now if now is not None else time.monotonic()
        with self._lock:
            if self.state == "closed":
                return True
            if self.state == "open":
                if ts - self.opened_at >= self.recovery_timeout_seconds:
                    self.state = "half_open"
                    return True
                return False
            return True  # half_open trial

    def record_success(self) -> None:
        with self._lock:
            self.consecutive_failures = 0
            self.state = "closed"

    def record_failure(self, now: Optional[float] = None) -> None:
        ts = now if now is not None else time.monotonic()
        with self._lock:
            self.consecutive_failures += 1
            if self.state == "half_open" or self.consecutive_failures >= self.failure_threshold:
                self.state = "open"
                self.opened_at = ts

