"""In-memory rate limiting. This assumes a single API process; see ADR 0001."""

import time
from collections import deque
from collections.abc import Callable
from threading import Lock


class RateLimiter:
    """Allow at most `limit` attempts per key in any `window` seconds."""

    def __init__(
        self, limit: int, window: float, clock: Callable[[], float] = time.monotonic
    ) -> None:
        self._limit = limit
        self._window = window
        self._clock = clock
        self._attempts: dict[str, deque[float]] = {}
        self._lock = Lock()

    def attempt(self, key: str) -> bool:
        """Record an attempt and return whether it is allowed."""
        now = self._clock()
        with self._lock:
            for name, times in list(self._attempts.items()):
                while times and times[0] <= now - self._window:
                    times.popleft()
                if not times:
                    del self._attempts[name]
            times = self._attempts.setdefault(key, deque())
            if len(times) >= self._limit:
                return False
            times.append(now)
            return True

    def reset(self, key: str) -> None:
        with self._lock:
            self._attempts.pop(key, None)
