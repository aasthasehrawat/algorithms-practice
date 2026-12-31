"""A bloom filter: no false negatives, a tunable rate of false positives.

Bits live in a bytearray. Each item sets k bits, derived from one 128-bit hash
split in two and combined as h1 + i*h2, which is the standard way to get k
independent-looking hashes from one digest. The expected false positive rate is
(1 - e^(-k*n/m))^k.
"""

from __future__ import annotations

import hashlib
import math
from typing import Iterable


def _bits_for(capacity: int, false_positive_rate: float) -> int:
    return max(1, math.ceil(-(capacity * math.log(false_positive_rate)) / (math.log(2) ** 2)))


def _hashes_for(capacity: int, bits: int) -> int:
    return max(1, round((bits / capacity) * math.log(2)))


class BloomFilter:
    def __init__(self, capacity: int, false_positive_rate: float = 0.01) -> None:
        if capacity < 1:
            raise ValueError("capacity must be at least 1")
        if not 0 < false_positive_rate < 1:
            raise ValueError("false_positive_rate must be between 0 and 1")
        self._bits = _bits_for(capacity, false_positive_rate)
        self._hashes = _hashes_for(capacity, self._bits)
        self._store = bytearray((self._bits + 7) // 8)
        self._count = 0

    def _indexes(self, item: str):
        digest = hashlib.blake2b(item.encode("utf-8"), digest_size=16).digest()
        h1 = int.from_bytes(digest[:8], "big")
        h2 = int.from_bytes(digest[8:], "big") | 1  # keep h2 odd so it walks the whole ring
        for i in range(self._hashes):
            yield (h1 + i * h2) % self._bits

    def add(self, item: str) -> None:
        for index in self._indexes(item):
            self._store[index // 8] |= 1 << (index % 8)
        self._count += 1

    def __contains__(self, item: str) -> bool:
        for index in self._indexes(item):
            if not self._store[index // 8] & (1 << (index % 8)):
                return False
        return True

    def add_all(self, items: Iterable[str]) -> None:
        for item in items:
            self.add(item)

    @property
    def bit_count(self) -> int:
        return self._bits

    @property
    def hash_count(self) -> int:
        return self._hashes

    @property
    def items_added(self) -> int:
        return self._count

    @property
    def fill_ratio(self) -> float:
        set_bits = sum(bin(byte).count("1") for byte in self._store)
        return set_bits / self._bits
