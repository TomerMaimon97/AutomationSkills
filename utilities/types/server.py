"""A request to a server that runs inside the test, and its answer."""

import json
from collections.abc import Mapping
from dataclasses import dataclass, field

from utilities.types.json import Json


@dataclass(frozen=True, slots=True, kw_only=True)
class ServerRequest:
    """A request. ``content`` is sent as it is, instead of ``data``."""

    method: str
    path: str
    data: Json = None
    content: bytes | None = None
    params: Mapping[str, str | int] = field(default_factory=dict)
    headers: Mapping[str, str] = field(default_factory=dict)
    token: str | None = field(default=None, repr=False)


@dataclass(frozen=True, slots=True, kw_only=True)
class ServerResponse:
    """An answer, in the form that ``ResponseVerifier`` reads."""

    status: int
    url: str
    headers: Mapping[str, str]
    body: str

    def json(self) -> object:
        """Return the body, read as JSON."""
        return json.loads(self.body)

    def text(self) -> str:
        """Return the body."""
        return self.body
