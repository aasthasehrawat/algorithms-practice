ALPHABET = "0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"
_BASE = len(ALPHABET)
_INDEX = {ch: i for i, ch in enumerate(ALPHABET)}


def encode(number: int) -> str:
    """Base62 a non-negative integer, shortest form, no padding."""
    if number < 0:
        raise ValueError("only non-negative integers encode")
    if number == 0:
        return ALPHABET[0]
    digits = []
    while number:
        number, rem = divmod(number, _BASE)
        digits.append(ALPHABET[rem])
    return "".join(reversed(digits))


def decode(text: str) -> int:
    if not text:
        raise ValueError("empty string has no value")
    total = 0
    for ch in text:
        try:
            digit = _INDEX[ch]
        except KeyError:
            raise ValueError(f"not a base62 digit: {ch!r}") from None
        total = total * _BASE + digit
    return total
