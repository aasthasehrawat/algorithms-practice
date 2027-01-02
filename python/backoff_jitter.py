import random
from typing import Optional


def full_jitter(attempt: int, base_ms: int = 100, cap_ms: int = 30_000, rng: Optional[random.Random] = None) -> int:
    """Delay for a retry: a random point in [0, min(cap, base * 2**attempt))."""
    if attempt < 0:
        raise ValueError("attempt starts at 0")
    if base_ms <= 0 or cap_ms <= 0:
        raise ValueError("base and cap must be positive")
    ceiling = min(cap_ms, base_ms * (2 ** attempt))
    source = rng or random
    return int(source.random() * ceiling)


def equal_jitter(attempt: int, base_ms: int = 100, cap_ms: int = 30_000, rng: Optional[random.Random] = None) -> int:
    """Half the ceiling is fixed, the other half is random: never 0, never the full wait."""
    if attempt < 0:
        raise ValueError("attempt starts at 0")
    if base_ms <= 0 or cap_ms <= 0:
        raise ValueError("base and cap must be positive")
    ceiling = min(cap_ms, base_ms * (2 ** attempt))
    half = ceiling / 2
    source = rng or random
    return int(half + source.random() * half)
