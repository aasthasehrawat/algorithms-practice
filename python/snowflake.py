import threading
import time

EPOCH_MS = 1_704_067_200_000  # 2024-01-01T00:00:00Z
NODE_BITS = 10
SEQUENCE_BITS = 12
MAX_NODE = (1 << NODE_BITS) - 1
MAX_SEQUENCE = (1 << SEQUENCE_BITS) - 1


class Snowflake:
    """Time-ordered 64-bit ids: 41 bits of milliseconds, 10 of node, 12 of sequence."""

    def __init__(self, node: int, clock=time.time) -> None:
        if not 0 <= node <= MAX_NODE:
            raise ValueError(f"node must be 0..{MAX_NODE}")
        self.node = node
        self._clock = clock
        self._last_ms = -1
        self._sequence = 0
        self._lock = threading.Lock()

    def next_id(self) -> int:
        with self._lock:
            now_ms = int(self._clock() * 1000) - EPOCH_MS
            if now_ms < self._last_ms:
                raise RuntimeError("clock moved backwards")
            if now_ms == self._last_ms:
                self._sequence = (self._sequence + 1) & MAX_SEQUENCE
                if self._sequence == 0:
                    now_ms = self._wait_next_ms(now_ms)
            else:
                self._sequence = 0
            self._last_ms = now_ms
            return (now_ms << (NODE_BITS + SEQUENCE_BITS)) | (self.node << SEQUENCE_BITS) | self._sequence

    def _wait_next_ms(self, now_ms: int) -> int:
        while True:
            candidate = int(self._clock() * 1000) - EPOCH_MS
            if candidate > now_ms:
                return candidate

    @staticmethod
    def timestamp_of(identifier: int) -> int:
        return (identifier >> (NODE_BITS + SEQUENCE_BITS)) + EPOCH_MS

    @staticmethod
    def node_of(identifier: int) -> int:
        return (identifier >> SEQUENCE_BITS) & MAX_NODE
