"""Files that tests send."""

from dataclasses import dataclass


@dataclass(frozen=True, slots=True, kw_only=True)
class Upload:
    """A file that exists only in memory. It is empty unless it gets content."""

    name: str
    media_type: str
    content: bytes = b""
