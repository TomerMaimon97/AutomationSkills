"""A stand-in for a real API response."""

from dataclasses import dataclass

from resources.test_data.products import ERROR_BODY, PRODUCTS_URL


@dataclass(frozen=True, slots=True)
class FakeResponse:
    """Stands in for a Playwright API response."""

    status: int
    url: str = PRODUCTS_URL

    def text(self) -> str:
        """Return a response body."""
        return ERROR_BODY
