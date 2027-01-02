from typing import Dict, List
from urllib.parse import quote, unquote_plus


def parse_query(query: str) -> Dict[str, List[str]]:
    """Repeated keys keep every value, in order. A key with no value maps to an empty string."""
    result: Dict[str, List[str]] = {}
    for chunk in query.lstrip("?").split("&"):
        if chunk == "":
            continue
        name, sep, value = chunk.partition("=")
        key = unquote_plus(name)
        result.setdefault(key, []).append(unquote_plus(value) if sep else "")
    return result


def build_query(values: Dict[str, List[str]]) -> str:
    """Stable order, keys sorted, values in the order they were given."""
    parts: List[str] = []
    for key in sorted(values):
        for value in values[key]:
            parts.append(f"{quote(key, safe='')}={quote(value, safe='')}")
    return "&".join(parts)


def first(query: str, name: str, default=None):
    found = parse_query(query).get(name)
    return found[0] if found else default
