"""Attack strings used by the penetration tests."""

from dataclasses import dataclass


@dataclass(frozen=True, slots=True, kw_only=True)
class Injection:
    """One attack string, with a short name that becomes the test's id."""

    name: str
    text: str
