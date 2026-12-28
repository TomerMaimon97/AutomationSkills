"""What verifications need from a request that the browser sent."""

from collections.abc import Mapping
from dataclasses import dataclass
from typing import Protocol


class Request(Protocol):
    """The parts of a request that verifications need."""

    @property
    def headers(self) -> Mapping[str, str]:
        """Headers, with names in lower case."""

    @property
    def url(self) -> str:
        """Full address, with the query."""

    @property
    def post_data(self) -> str | None:
        """Body, if there is one."""


class AwaitedRequest(Protocol):
    """A request that a test waits for."""

    @property
    def value(self) -> Request:
        """The request, once it has been sent."""


@dataclass(frozen=True, slots=True, kw_only=True)
class AllowedChange:
    """A request that a guarded test may send, although it changes something."""

    method: str
    path: str
    """Pattern of the whole path in the site's API, without regard to capitals."""
