import re

_UNITS = {"d": 86400, "h": 3600, "m": 60, "s": 1}
_PART = re.compile(r"(\d+)([dhms])")


def parse_duration(text: str) -> int:
    """Seconds from a duration like "1h30m", "45s" or "2d12h". Units must run large to small."""
    raw = text.strip().lower()
    if not raw:
        raise ValueError("empty duration")
    if raw.isdigit():
        return int(raw)
    position = 0
    total = 0
    last_unit = None
    for match in _PART.finditer(raw):
        if match.start() != position:
            raise ValueError(f"cannot read duration {text!r}")
        amount, unit = int(match.group(1)), match.group(2)
        if last_unit is not None and _UNITS[unit] >= _UNITS[last_unit]:
            raise ValueError(f"units out of order in {text!r}")
        total += amount * _UNITS[unit]
        last_unit = unit
        position = match.end()
    if position != len(raw):
        raise ValueError(f"cannot read duration {text!r}")
    return total
