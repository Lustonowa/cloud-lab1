
import threading
import time
from typing import Any


class TTLCache:
    def __init__(self, ttl_seconds: int = 45):
        self.ttl_seconds = ttl_seconds
        self._items: dict[str, tuple[float, Any]] = {}
        self._lock = threading.Lock()
        self._hits = 0
        self._misses = 0

    def get(self, key: str):
        with self._lock:
            item = self._items.get(key)

            if item is None:
                self._misses += 1
                return None

            expires_at, value = item

            if time.monotonic() >= expires_at:
                del self._items[key]
                self._misses += 1
                return None

            self._hits += 1
            return value

    def set(self, key: str, value: Any):
        with self._lock:
            expires_at = time.monotonic() + self.ttl_seconds
            self._items[key] = (expires_at, value)

    def invalidate(self, key: str | None = None):
        with self._lock:
            if key is None:
                self._items.clear()
            else:
                self._items.pop(key, None)

    def stats(self):
        with self._lock:
            total = self._hits + self._misses
            hit_rate = (
                round(self._hits / total * 100, 2)
                if total > 0 else 0
            )

            return {
                "hits": self._hits,
                "misses": self._misses,
                "hit_rate_percent": hit_rate,
                "entries": len(self._items),
                "ttl_seconds": self.ttl_seconds
            }
