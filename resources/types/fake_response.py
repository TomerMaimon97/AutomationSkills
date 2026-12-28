"""A stand-in for a real API response."""

from dataclasses import dataclass

from resources.test_data.products import ERROR_BODY, PRODUCTS_URL


@dataclass(frozen=True, slots=True)
class FakeResponse:
    """Stands in for a Playwright API response."""

    status: int
    data: object = None
    url: str = PRODUCTS_URL

    def json(self) -> object:
        """Return the response data."""
        return self.data

    def text(self) -> str:
        """Return a response body."""
        return ERROR_BODY
