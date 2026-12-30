"""A stand-in for a real API response."""

from collections.abc import Mapping
from dataclasses import dataclass, field

from resources.test_data.products import ERROR_BODY, PRODUCTS_URL


@dataclass(frozen=True, slots=True)
class FakeResponse:
    """Stands in for a Playwright API response."""

    status: int
    data: object = None
    url: str = PRODUCTS_URL
    body: str = ERROR_BODY
    headers: Mapping[str, str] = field(default_factory=dict)

    def json(self) -> object:
        """Return the response data."""
        return self.data

    def text(self) -> str:
        """Return a response body."""
        return self.body
