from dataclasses import dataclass
from typing import Optional

MAX_LIMIT = 100
DEFAULT_LIMIT = 20


@dataclass(frozen=True)
class Page:
    limit: int
    offset: int


def parse_page(limit: Optional[str], offset: Optional[str]) -> Page:
    """Read limit and offset from query strings, clamping instead of failing on silly values."""
    return Page(limit=_read_limit(limit), offset=_read_offset(offset))


def _read_limit(raw: Optional[str]) -> int:
    if raw is None or raw == "":
        return DEFAULT_LIMIT
    value = int(raw)
    if value < 1:
        return 1
    return min(value, MAX_LIMIT)


def _read_offset(raw: Optional[str]) -> int:
    if raw is None or raw == "":
        return 0
    return max(0, int(raw))
