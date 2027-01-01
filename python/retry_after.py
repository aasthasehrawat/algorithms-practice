from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from typing import Optional


def parse_retry_after(value: str, now: Optional[datetime] = None) -> int:
    """Seconds to wait from a Retry-After header, which is either a delay or an HTTP date."""
    text = value.strip()
    if not text:
        raise ValueError("empty Retry-After")
    if text.isdigit():
        return int(text)
    try:
        when = parsedate_to_datetime(text)
    except (TypeError, ValueError):
        raise ValueError(f"not a Retry-After value: {value!r}") from None
    if when.tzinfo is None:
        when = when.replace(tzinfo=timezone.utc)
    reference = now or datetime.now(timezone.utc)
    delta = (when - reference).total_seconds()
    return max(0, int(delta))
