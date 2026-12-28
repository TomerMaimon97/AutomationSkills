"""Stand-ins for what a browser gives us."""

from collections.abc import Mapping
from dataclasses import dataclass

from resources.test_data.reports import FILL_ERROR
from utilities.integrations.playwright_utils.playwright_browser import BrowserError


@dataclass(frozen=True, slots=True, kw_only=True)
class FakeRequest:
    """Stands in for a request that the browser sent."""

    headers: Mapping[str, str]


@dataclass(frozen=True, slots=True)
class BrokenField:
    """Stands in for a field that cannot be filled. Its error quotes the text, as Playwright's."""

    def fill(self, text: str) -> None:
        """Fail in the way Playwright does."""
        raise BrowserError(FILL_ERROR.format(text=text))
