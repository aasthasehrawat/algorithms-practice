"""Sliding-window rate limiter: at most `limit` events in any `window` seconds."""

import time
from collections import deque


class SlidingWindowLimiter:
    def __init__(self, limit, window_seconds, clock=time.monotonic):
        if limit < 1 or window_seconds <= 0:
            raise ValueError("limit and window must be positive")
        self.limit = limit
        self.window = float(window_seconds)
        self._clock = clock
        self._events = deque()

    def _trim(self, now):
        cutoff = now - self.window
        while self._events and self._events[0] <= cutoff:
            self._events.popleft()

    def allow(self):
        now = self._clock()
        self._trim(now)
        if len(self._events) < self.limit:
            self._events.append(now)
            return True
        return False

    def retry_after(self):
        now = self._clock()
        self._trim(now)
        if len(self._events) < self.limit:
            return 0.0
        return self._events[0] + self.window - now
