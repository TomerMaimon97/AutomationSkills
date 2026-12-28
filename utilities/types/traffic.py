"""The network traffic that a browser tab caused."""

from dataclasses import dataclass


@dataclass(frozen=True, slots=True, kw_only=True)
class Exchange:
    """One request of the browser and how it was answered, without data or headers."""

    method: str
    path: str
    """Path below the captured address, without the query, which may hold private text."""
    status: int | None
    """HTTP status code, or nothing if the connection broke."""
