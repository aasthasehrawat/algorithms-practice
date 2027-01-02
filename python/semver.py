import re
from dataclasses import dataclass
from typing import Optional, Tuple

_PATTERN = re.compile(
    r"^(?P<major>0|[1-9]\d*)\.(?P<minor>0|[1-9]\d*)\.(?P<patch>0|[1-9]\d*)"
    r"(?:-(?P<pre>[0-9A-Za-z.-]+))?(?:\+(?P<build>[0-9A-Za-z.-]+))?$"
)


@dataclass(frozen=True)
class Version:
    major: int
    minor: int
    patch: int
    prerelease: Tuple[str, ...] = ()
    build: Optional[str] = None

    def __str__(self) -> str:
        core = f"{self.major}.{self.minor}.{self.patch}"
        if self.prerelease:
            core += "-" + ".".join(self.prerelease)
        if self.build:
            core += "+" + self.build
        return core


def parse(text: str) -> Version:
    match = _PATTERN.match(text.strip())
    if match is None:
        raise ValueError(f"not a semantic version: {text!r}")
    pre = match.group("pre")
    return Version(
        major=int(match.group("major")),
        minor=int(match.group("minor")),
        patch=int(match.group("patch")),
        prerelease=tuple(pre.split(".")) if pre else (),
        build=match.group("build"),
    )


def _compare_identifier(left: str, right: str) -> int:
    left_numeric = left.isdigit()
    right_numeric = right.isdigit()
    if left_numeric and right_numeric:
        return (int(left) > int(right)) - (int(left) < int(right))
    if left_numeric:
        return -1
    if right_numeric:
        return 1
    return (left > right) - (left < right)


def compare(left: Version, right: Version) -> int:
    """-1, 0 or 1. Build metadata is ignored, as the spec says."""
    for a, b in ((left.major, right.major), (left.minor, right.minor), (left.patch, right.patch)):
        if a != b:
            return 1 if a > b else -1
    if left.prerelease and not right.prerelease:
        return -1
    if right.prerelease and not left.prerelease:
        return 1
    for a, b in zip(left.prerelease, right.prerelease):
        result = _compare_identifier(a, b)
        if result:
            return result
    if len(left.prerelease) != len(right.prerelease):
        return 1 if len(left.prerelease) > len(right.prerelease) else -1
    return 0
