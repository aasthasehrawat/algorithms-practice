import heapq
from collections import Counter


def top_k(words, k):
    """The k most frequent words, most frequent first. Ties break alphabetically."""
    if k <= 0:
        return []
    counts = Counter(words)
    # heapq is a min-heap, so push a tuple whose first field reverses the count
    heap = []
    for word, count in counts.items():
        heapq.heappush(heap, (count, _Reverse(word)))
        if len(heap) > k:
            heapq.heappop(heap)
    return [item[1].value for item in sorted(heap, key=lambda x: (-x[0], x[1].value))]


class _Reverse:
    """Wrapper so equal counts order alphabetically in a min-heap."""

    __slots__ = ("value",)

    def __init__(self, value):
        self.value = value

    def __lt__(self, other):
        return self.value > other.value
