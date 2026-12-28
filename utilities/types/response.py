"""What verifications need from an API response."""

from typing import Protocol


class Response(Protocol):
    """The parts of an API response that verifications need."""

    @property
    def status(self) -> int:
        """HTTP status code."""

    @property
    def url(self) -> str:
        """Address that answered."""

    def json(self) -> object:
        """Response body, read as JSON."""

    def text(self) -> str:
        """Response body."""
