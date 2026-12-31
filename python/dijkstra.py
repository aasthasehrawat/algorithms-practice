import heapq
from typing import Dict, List, Tuple

Graph = Dict[str, List[Tuple[str, float]]]


def shortest_paths(graph: Graph, start: str) -> Tuple[Dict[str, float], Dict[str, str]]:
    if start not in graph:
        raise KeyError(start)
    dist: Dict[str, float] = {start: 0.0}
    prev: Dict[str, str] = {}
    pq: List[Tuple[float, str]] = [(0.0, start)]

    while pq:
        d, node = heapq.heappop(pq)
        if d > dist.get(node, float("inf")):
            continue
        for nxt, weight in graph[node]:
            if weight < 0:
                raise ValueError(f"negative edge {node}->{nxt}")
            cand = d + weight
            if cand < dist.get(nxt, float("inf")):
                dist[nxt] = cand
                prev[nxt] = node
                heapq.heappush(pq, (cand, nxt))

    return dist, prev


def path_to(prev: Dict[str, str], start: str, end: str) -> List[str]:
    if end != start and end not in prev:
        return []
    out = [end]
    while out[-1] != start:
        out.append(prev[out[-1]])
    return list(reversed(out))
