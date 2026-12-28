"""A change to one setting."""

from dataclasses import dataclass


@dataclass(frozen=True, slots=True, kw_only=True)
class Change:
    """A change to one setting that must be rejected."""

    field: str
    value: str | int | None
