def truncate_bytes(text: str, limit: int) -> str:
    """Longest prefix of text whose UTF-8 encoding is at most limit bytes."""
    if limit < 0:
        raise ValueError("limit must be non-negative")
    used = 0
    for index, ch in enumerate(text):
        width = len(ch.encode("utf-8"))
        if used + width > limit:
            return text[:index]
        used += width
    return text
