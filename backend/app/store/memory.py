from __future__ import annotations

import json
import threading
from collections import deque
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class StoredAnalysis:
    id: str
    created_at: datetime
    provider: str
    model: str
    input_hash: str
    input_len: int
    input_preview: str
    input_text: str | None
    result: dict[str, Any]


class InMemoryStore:
    def __init__(self, *, max_records: int):
        self._max = max(1, int(max_records))
        self._lock = threading.Lock()
        self._items: deque[StoredAnalysis] = deque(maxlen=self._max)

    def append(self, item: StoredAnalysis) -> None:
        with self._lock:
            self._items.append(item)

    def latest(self, limit: int) -> list[StoredAnalysis]:
        lim = max(1, min(int(limit), self._max))
        with self._lock:
            items = list(self._items)
        return list(reversed(items))[:lim]

    def seed_from_path(self, path: str) -> None:
        p = Path(path)
        if not p.exists() or not p.is_file():
            return
        raw = p.read_text(encoding="utf-8").strip()
        if not raw:
            return
        data = json.loads(raw)
        if not isinstance(data, list):
            return
        for obj in data:
            if not isinstance(obj, dict):
                continue
            try:
                created_at = obj.get("created_at")
                if isinstance(created_at, str):
                    created_at_dt = datetime.fromisoformat(created_at.replace("Z", "+00:00"))
                elif isinstance(created_at, datetime):
                    created_at_dt = created_at
                else:
                    created_at_dt = datetime.utcnow()

                self.append(
                    StoredAnalysis(
                        id=str(obj.get("id") or ""),
                        created_at=created_at_dt,
                        provider=str(obj.get("provider") or ""),
                        model=str(obj.get("model") or ""),
                        input_hash=str(obj.get("input_hash") or ""),
                        input_len=int(obj.get("input_len") or 0),
                        input_preview=str(obj.get("input_preview") or ""),
                        input_text=obj.get("input_text") if isinstance(obj.get("input_text"), str) else None,
                        result=obj.get("result") if isinstance(obj.get("result"), dict) else {},
                    )
                )
            except Exception:
                continue

