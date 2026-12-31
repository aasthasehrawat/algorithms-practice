"""A token bucket, the smallest useful rate limiter.

The bucket holds at most ``capacity`` tokens and refills at ``rate_per_second``.
A request spends ``cost`` tokens; if there are not enough, it is refused and the
caller is told how long to wait before trying again.

Time is injected, so the tests run on a fake clock instead of sleeping.
"""

from __future__ import annotations

import time
from dataclasses import dataclass
from typing import Callable


@dataclass(frozen=True)
class Decision:
    """The answer for one request."""

    allowed: bool
    remaining: float
    retry_after: float


class TokenBucket:
    def __init__(
        self,
        capacity: float,
        rate_per_second: float,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        if capacity <= 0:
            raise ValueError("capacity must be positive")
        if rate_per_second <= 0:
            raise ValueError("rate_per_second must be positive")
        self._capacity = float(capacity)
        self._rate = float(rate_per_second)
        self._clock = clock
        self._tokens = float(capacity)
        self._last = clock()

    def _refill(self) -> None:
        now = self._clock()
        elapsed = now - self._last
        if elapsed <= 0:
            return
        self._tokens = min(self._capacity, self._tokens + elapsed * self._rate)
        self._last = now

    def take(self, cost: float = 1.0) -> Decision:
        if cost <= 0:
            raise ValueError("cost must be positive")
        self._refill()
        if self._tokens >= cost:
            self._tokens -= cost
            return Decision(True, self._tokens, 0.0)
        missing = cost - self._tokens
        return Decision(False, self._tokens, missing / self._rate)

    @property
    def tokens(self) -> float:
        """Current token count, after refilling for the elapsed time."""
        self._refill()
        return self._tokens
