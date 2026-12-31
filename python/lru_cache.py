"""An LRU cache with O(1) reads, writes and evictions.

A dict gives the O(1) lookup; a doubly linked list, threaded through the same
nodes, gives the O(1) move-to-front and evict-from-back. Sentinels at both ends
remove every edge case from the pointer work.
"""

from __future__ import annotations

from typing import Dict, Optional


class _Node:
    __slots__ = ("key", "value", "prev", "next")

    def __init__(self, key: Optional[str] = None, value: object = None) -> None:
        self.key = key
        self.value = value
        self.prev: Optional[_Node] = None
        self.next: Optional[_Node] = None


class LRUCache:
    def __init__(self, capacity: int) -> None:
        if capacity <= 0:
            raise ValueError("capacity must be positive")
        self._capacity = capacity
        self._nodes: Dict[str, _Node] = {}
        self._head = _Node()
        self._tail = _Node()
        self._head.next = self._tail
        self._tail.prev = self._head

    def _unlink(self, node: _Node) -> None:
        node.prev.next = node.next
        node.next.prev = node.prev

    def _push_front(self, node: _Node) -> None:
        node.next = self._head.next
        node.prev = self._head
        self._head.next.prev = node
        self._head.next = node

    def get(self, key: str) -> Optional[object]:
        node = self._nodes.get(key)
        if node is None:
            return None
        self._unlink(node)
        self._push_front(node)
        return node.value

    def put(self, key: str, value: object) -> None:
        node = self._nodes.get(key)
        if node is not None:
            node.value = value
            self._unlink(node)
            self._push_front(node)
            return
        if len(self._nodes) == self._capacity:
            evicted = self._tail.prev
            self._unlink(evicted)
            del self._nodes[evicted.key]
        node = _Node(key, value)
        self._nodes[key] = node
        self._push_front(node)

    def keys(self) -> list:
        """Keys from most to least recently used."""
        out = []
        node = self._head.next
        while node is not self._tail:
            out.append(node.key)
            node = node.next
        return out

    def __len__(self) -> int:
        return len(self._nodes)
