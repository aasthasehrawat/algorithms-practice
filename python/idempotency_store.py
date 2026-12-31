"""Remember the answer to a request so a retry does not do the work twice.

The key is the client's idempotency key. The value is the hash of the request
plus the response that was returned, with an expiry. Three outcomes matter:

* a new key            -> store the response and return it as new
* the same key, same request hash -> replay the stored response
* the same key, different hash    -> refuse, because the client reused a key

The clock is injected so expiry is tested without sleeping.
"""

from __future__ import annotations

import time
from dataclasses import dataclass
from typing import Callable, Dict, Generic, Optional, TypeVar

T = TypeVar("T")


class IdempotencyConflict(Exception):
    """The key was already used with a different request."""


@dataclass
class _Entry(Generic[T]):
    request_hash: str
    response: T
    expires_at: float


@dataclass(frozen=True)
class Lookup(Generic[T]):
    replayed: bool
    response: Optional[T]


class IdempotencyStore(Generic[T]):
    def __init__(
        self,
        ttl_seconds: float,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        if ttl_seconds <= 0:
            raise ValueError("ttl_seconds must be positive")
        self._ttl = float(ttl_seconds)
        self._clock = clock
        self._entries: Dict[str, _Entry[T]] = {}

    def _purge(self, now: float) -> None:
        expired = [k for k, e in self._entries.items() if e.expires_at <= now]
        for key in expired:
            del self._entries[key]

    def lookup(self, key: str, request_hash: str) -> Lookup[T]:
        now = self._clock()
        self._purge(now)
        entry = self._entries.get(key)
        if entry is None:
            return Lookup(replayed=False, response=None)
        if entry.request_hash != request_hash:
            raise IdempotencyConflict(
                f"idempotency key {key!r} was used with a different request"
            )
        return Lookup(replayed=True, response=entry.response)

    def store(self, key: str, request_hash: str, response: T) -> None:
        now = self._clock()
        self._purge(now)
        existing = self._entries.get(key)
        if existing is not None and existing.request_hash != request_hash:
            raise IdempotencyConflict(
                f"idempotency key {key!r} was used with a different request"
            )
        self._entries[key] = _Entry(
            request_hash=request_hash,
            response=response,
            expires_at=now + self._ttl,
        )

    def __len__(self) -> int:
        self._purge(self._clock())
        return len(self._entries)
