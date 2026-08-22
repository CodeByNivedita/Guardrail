import threading
import time
from collections import defaultdict, deque


class SlidingWindowRateLimiter:
    """
    Tracks request timestamps per client key (e.g. IP address) in a
    rolling time window. In-memory only — resets if the process
    restarts, and doesn't share state across multiple backend
    instances. That's a fine trade-off for a single-instance portfolio
    deployment; a real multi-instance deployment would back this with
    Redis instead.
    """

    def __init__(self, max_requests: int, window_seconds: float):
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self._hits = defaultdict(deque)
        self._lock = threading.Lock()

    def check(self, key: str) -> tuple[bool, float]:
        """
        Returns (allowed, retry_after_seconds).
        """
        now = time.monotonic()

        with self._lock:
            hits = self._hits[key]

            while hits and now - hits[0] > self.window_seconds:
                hits.popleft()

            if len(hits) >= self.max_requests:
                retry_after = round(self.window_seconds - (now - hits[0]), 1)
                return False, max(retry_after, 0.1)

            hits.append(now)
            return True, 0.0


# 20 requests per 60 seconds per client — generous enough for genuine
# testing/demo use, tight enough to stop a runaway script from burning
# through the Gemini quota.
rate_limiter = SlidingWindowRateLimiter(max_requests=20, window_seconds=60)