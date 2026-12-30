"""What verifications need from an API response."""

from collections.abc import Mapping
from typing import Protocol


class Response(Protocol):
    """The parts of an API response that verifications need."""

    @property
    def status(self) -> int:
        """HTTP status code."""

    @property
    def url(self) -> str:
        """Address that answered."""

    @property
    def headers(self) -> Mapping[str, str]:
        """Response headers, by lower-case name."""

    def json(self) -> object:
        """Response body, read as JSON."""

    def text(self) -> str:
        """Response body."""


class AwaitedResponse(Protocol):
    """A response that a test waits for."""

    @property
    def value(self) -> Response:
        """The response, once it has arrived."""
