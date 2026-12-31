"""Startup order for services with dependencies, or the cycle that prevents it.

Kahn's algorithm: repeatedly take the nodes with nothing left to wait for. If
the graph still has nodes when nothing is ready, those nodes form (or depend on)
a cycle, and the error names them instead of reporting a generic failure.
"""

from __future__ import annotations

from collections import deque
from typing import Dict, Iterable, List, Sequence


class CycleError(ValueError):
    def __init__(self, remaining: Sequence[str]) -> None:
        self.remaining = list(remaining)
        super().__init__(
            "dependency cycle among: " + ", ".join(sorted(self.remaining))
        )


def startup_order(
    nodes: Iterable[str], edges: Dict[str, Iterable[str]]
) -> List[str]:
    """Return every node once, with each node after everything it depends on.

    ``edges[node]`` lists what ``node`` needs to have started first.
    """
    known = list(dict.fromkeys(nodes))
    known_set = set(known)
    for node, deps in edges.items():
        if node not in known_set:
            raise KeyError(f"unknown node in edges: {node}")
        for dep in deps:
            if dep not in known_set:
                raise KeyError(f"unknown dependency: {dep}")

    waiting_on = {node: set(edges.get(node, ())) for node in known}
    dependents: Dict[str, List[str]] = {node: [] for node in known}
    for node, deps in waiting_on.items():
        for dep in deps:
            dependents[dep].append(node)

    ready = deque(node for node in known if not waiting_on[node])
    order: List[str] = []
    while ready:
        node = ready.popleft()
        order.append(node)
        for dependent in dependents[node]:
            waiting_on[dependent].discard(node)
            if not waiting_on[dependent]:
                ready.append(dependent)

    if len(order) != len(known):
        stuck = [node for node in known if node not in set(order)]
        raise CycleError(stuck)
    return order
