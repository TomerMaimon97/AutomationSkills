"""Stand-ins for what a browser gives us."""

from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from typing import Final

from resources.names import UrlPattern
from resources.test_data.reports import FILL_ERROR, REDIRECTS_FOLLOWED
from resources.types.fake_response import FakeResponse
from utilities.integrations.playwright_utils.playwright_errors import BrowserError

# What a site answers when a test does not say otherwise.
GOOD_ANSWER: Final = FakeResponse(200)


@dataclass(frozen=True, slots=True, kw_only=True)
class FakeRequest:
    """Stands in for a request that the browser sent."""

    headers: Mapping[str, str] = field(default_factory=dict)
    method: str = "GET"
    url: str = ""
    post_data: str | None = None


@dataclass(frozen=True, slots=True)
class BrokenField:
    """Stands in for a field that cannot be filled. Its error quotes the text, as Playwright's."""

    def fill(self, text: str) -> None:
        """Fail in the way Playwright does."""
        raise BrowserError(FILL_ERROR.format(text=text))


@dataclass(frozen=True, slots=True)
class WorkingField:
    """Stands in for a field that accepts every text."""

    def fill(self, text: str) -> None:
        """Accept the text."""


@dataclass(slots=True)
class FakeRoute:
    """Stands in for a request that was caught on its way, and remembers what became of it."""

    request: FakeRequest
    answer: FakeResponse = GOOD_ANSWER
    passed_on: bool = False
    stopped: bool = False
    answered: bool = False

    def fallback(self) -> None:
        """Let the next handler decide, or the network if there is none."""
        self.passed_on = True

    def fetch(self, *, max_redirects: int) -> FakeResponse:
        """Return the site's answer. Only a guard that follows no redirect is safe."""
        if max_redirects != 0:
            raise BrowserError(REDIRECTS_FOLLOWED)
        return self.answer

    def fulfill(self, *, response: FakeResponse) -> None:
        """Give the browser an answer."""
        self.answered = response is self.answer

    def abort(self) -> None:
        """Stop the request."""
        self.stopped = True


@dataclass(slots=True)
class FakeTab:
    """Stands in for a browser tab and its context, where a handler for requests is set."""

    decide: Callable[[FakeRoute], None] | None = None

    @property
    def context(self) -> "FakeTab":
        """The tab itself, as it has no neighbours."""
        return self

    def route(self, url: str, handler: Callable[[FakeRoute], None]) -> None:
        """Remember the handler, which must see every address."""
        if url != UrlPattern.ANY:
            raise ValueError(url)
        self.decide = handler

    def send(self, method: str, url: str, status: int = 200) -> FakeRoute:
        """Let the handler decide about a request, which the site answers with this status."""
        route = FakeRoute(FakeRequest(method=method, url=url), FakeResponse(status))
        if self.decide is not None:
            self.decide(route)
        return route


@dataclass(frozen=True, slots=True)
class BusyTab:
    """Stands in for a browser tab that is sending a request when a handler is set."""

    sending: FakeRoute

    def route(self, _url: str, handler: Callable[[FakeRoute], None], **_: object) -> None:
        """Give the handler the request at once."""
        handler(self.sending)

    def on(self, event: str, handler: Callable[[FakeRequest], None]) -> None:
        """Accept a listener, which hears nothing because no other request follows."""

    def remove_listener(self, event: str, handler: Callable[[FakeRequest], None]) -> None:
        """Accept that a listener leaves."""
