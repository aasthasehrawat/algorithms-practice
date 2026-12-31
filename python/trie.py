from typing import Dict, List


class _Node:
    __slots__ = ("children", "end")

    def __init__(self) -> None:
        self.children: Dict[str, "_Node"] = {}
        self.end = False


class Trie:
    def __init__(self) -> None:
        self._root = _Node()

    def insert(self, word: str) -> None:
        node = self._root
        for ch in word:
            node = node.children.setdefault(ch, _Node())
        node.end = True

    def _walk(self, prefix: str) -> "_Node | None":
        node = self._root
        for ch in prefix:
            node = node.children.get(ch)
            if node is None:
                return None
        return node

    def contains(self, word: str) -> bool:
        node = self._walk(word)
        return node is not None and node.end

    def starts_with(self, prefix: str) -> bool:
        return self._walk(prefix) is not None

    def with_prefix(self, prefix: str, limit: int = 10) -> List[str]:
        node = self._walk(prefix)
        if node is None or limit <= 0:
            return []
        out: List[str] = []
        stack = [(node, prefix)]
        while stack and len(out) < limit:
            current, word = stack.pop()
            if current.end:
                out.append(word)
            for ch in sorted(current.children, reverse=True):
                stack.append((current.children[ch], word + ch))
        return out
