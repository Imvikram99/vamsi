from __future__ import annotations

import time
from collections import deque
from dataclasses import dataclass
from threading import Lock


@dataclass(frozen=True)
class RateLimitDecision:
    allowed: bool
    retry_after_s: int | None = None


class SlidingWindowRateLimiter:
    """
    Very small, in-memory sliding-window rate limiter.
    Per-process only (works for single instance, interview mode).
    """

    def __init__(self, *, rpm: int):
        self._rpm = max(1, int(rpm))
        self._lock = Lock()
        self._hits: dict[str, deque[float]] = {}

    def allow(self, key: str) -> RateLimitDecision:
        now = time.time()
        window_s = 60.0
        with self._lock:
            q = self._hits.get(key)
            if q is None:
                q = deque()
                self._hits[key] = q

            cutoff = now - window_s
            while q and q[0] < cutoff:
                q.popleft()

            if len(q) >= self._rpm:
                oldest = q[0]
                retry_after = max(1, int(window_s - (now - oldest)))
                return RateLimitDecision(allowed=False, retry_after_s=retry_after)

            q.append(now)
            return RateLimitDecision(allowed=True)

