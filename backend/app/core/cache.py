from __future__ import annotations

import time
from dataclasses import dataclass
from threading import Lock
from typing import Any


@dataclass(frozen=True)
class CacheEntry:
    expires_at: float
    value: dict[str, Any]


class TtlCache:
    """
    Small, in-memory TTL cache.
    Per-process only; best-effort eviction.
    """

    def __init__(self, *, ttl_s: int, max_items: int):
        self._ttl_s = max(0, int(ttl_s))
        self._max = max(1, int(max_items))
        self._lock = Lock()
        self._data: dict[str, CacheEntry] = {}

    def enabled(self) -> bool:
        return self._ttl_s > 0

    def get(self, key: str) -> dict[str, Any] | None:
        if not self.enabled():
            return None
        now = time.time()
        with self._lock:
            ent = self._data.get(key)
            if not ent:
                return None
            if ent.expires_at <= now:
                self._data.pop(key, None)
                return None
            return ent.value

    def set(self, key: str, value: dict[str, Any]) -> None:
        if not self.enabled():
            return
        now = time.time()
        with self._lock:
            if len(self._data) >= self._max:
                # best-effort eviction: drop expired first, else drop one arbitrary key
                expired = [k for k, v in self._data.items() if v.expires_at <= now]
                for k in expired[: max(1, len(expired))]:
                    self._data.pop(k, None)
                if len(self._data) >= self._max:
                    self._data.pop(next(iter(self._data)), None)

            self._data[key] = CacheEntry(expires_at=now + self._ttl_s, value=value)

