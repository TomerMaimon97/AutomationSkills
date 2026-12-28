"""What verifications need from a request that the browser sent."""

from collections.abc import Mapping
from typing import Protocol


class Request(Protocol):
    """The parts of a request that verifications need."""

    @property
    def headers(self) -> Mapping[str, str]:
        """Headers, with names in lower case."""


class AwaitedRequest(Protocol):
    """A request that a test waits for."""

    @property
    def value(self) -> Request:
        """The request, once it has been sent."""
