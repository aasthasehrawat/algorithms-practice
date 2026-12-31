from typing import Dict, Optional


class _Entry:
    __slots__ = ("key", "value", "freq")

    def __init__(self, key: str, value: object) -> None:
        self.key = key
        self.value = value
        self.freq = 1


class LFUCache:
    def __init__(self, capacity: int) -> None:
        if capacity < 0:
            raise ValueError("capacity must be non-negative")
        self.capacity = capacity
        self._entries: Dict[str, _Entry] = {}
        # freq -> keys in insertion order; dicts keep order and delete in O(1)
        self._buckets: Dict[int, Dict[str, None]] = {}
        self._min_freq = 0

    def get(self, key: str) -> Optional[object]:
        entry = self._entries.get(key)
        if entry is None:
            return None
        self._touch(entry)
        return entry.value

    def put(self, key: str, value: object) -> None:
        if self.capacity == 0:
            return
        entry = self._entries.get(key)
        if entry is not None:
            entry.value = value
            self._touch(entry)
            return
        if len(self._entries) >= self.capacity:
            self._evict()
        fresh = _Entry(key, value)
        self._entries[key] = fresh
        self._buckets.setdefault(1, {})[key] = None
        self._min_freq = 1

    def _touch(self, entry: _Entry) -> None:
        bucket = self._buckets[entry.freq]
        del bucket[entry.key]
        if not bucket:
            del self._buckets[entry.freq]
            if self._min_freq == entry.freq:
                self._min_freq += 1
        entry.freq += 1
        self._buckets.setdefault(entry.freq, {})[entry.key] = None

    def _evict(self) -> None:
        bucket = self._buckets[self._min_freq]
        key = next(iter(bucket))
        del bucket[key]
        if not bucket:
            del self._buckets[self._min_freq]
        del self._entries[key]
