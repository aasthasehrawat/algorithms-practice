"""A consistent hash ring, so removing a node moves only its own keys.

Each physical node gets ``virtual_nodes`` points on a 64-bit ring. A key is
looked up by hashing it and taking the first node point at or after it, wrapping
at the end. When a node leaves, only the keys that hashed to its points move.
"""

from __future__ import annotations

import bisect
import hashlib
from typing import Dict, Iterable, List, Optional, Tuple


def _hash(text: str) -> int:
    digest = hashlib.blake2b(text.encode("utf-8"), digest_size=8).digest()
    return int.from_bytes(digest, "big")


class ConsistentHashRing:
    def __init__(self, nodes: Iterable[str] = (), virtual_nodes: int = 100) -> None:
        if virtual_nodes < 1:
            raise ValueError("virtual_nodes must be at least 1")
        self._virtual_nodes = virtual_nodes
        self._ring: Dict[int, str] = {}
        self._points: List[int] = []
        self._nodes: Dict[str, List[int]] = {}
        for node in nodes:
            self.add_node(node)

    def add_node(self, node: str) -> None:
        if node in self._nodes:
            return
        points = []
        for i in range(self._virtual_nodes):
            point = _hash(f"{node}#{i}")
            while point in self._ring:  # astronomically unlikely, but never lose a node
                point = (point + 1) % (1 << 64)
            self._ring[point] = node
            points.append(point)
        self._nodes[node] = points
        self._points = sorted(self._ring)

    def remove_node(self, node: str) -> None:
        points = self._nodes.pop(node, None)
        if points is None:
            return
        for point in points:
            del self._ring[point]
        self._points = sorted(self._ring)

    def get_node(self, key: str) -> Optional[str]:
        if not self._points:
            return None
        point = _hash(key)
        index = bisect.bisect_left(self._points, point)
        if index == len(self._points):
            index = 0
        return self._ring[self._points[index]]

    def distribution(self, keys: Iterable[str]) -> Dict[str, int]:
        counts: Dict[str, int] = {node: 0 for node in self._nodes}
        for key in keys:
            node = self.get_node(key)
            if node is not None:
                counts[node] += 1
        return counts

    @property
    def nodes(self) -> List[str]:
        return list(self._nodes)
