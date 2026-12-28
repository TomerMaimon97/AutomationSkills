"""Playwright integration: the network traffic of a page."""

from collections.abc import Collection, Iterator
from contextlib import AbstractContextManager, contextmanager, suppress
from dataclasses import asdict
from urllib.parse import urlsplit

from playwright.sync_api import Page, Request, Response, Route

from resources.messages import Step
from resources.names import READING_METHODS, UrlPattern
from src.shared.types.environment import Environment
from utilities.integrations.allure_utils.allure_report import AllureReport
from utilities.integrations.playwright_utils.playwright_errors import BrowserTimeoutError
from utilities.integrations.playwright_utils.playwright_guard import ChangeGuard
from utilities.integrations.playwright_utils.playwright_held_request import HeldRequest
from utilities.types.json import Json
from utilities.types.request import AllowedChange, AwaitedRequest
from utilities.types.response import AwaitedResponse
from utilities.types.traffic import Exchange


class BrowserNetwork:
    """The network traffic of one page. Set it up before the traffic starts."""

    # How long a second request may take, in milliseconds. A site may rightly never send it.
    _patience = 3000

    def __init__(self, page: Page) -> None:
        self._page = page
        self._report = AllureReport()

    def mock_json(self, url: str, data: Json, status: int = 200) -> None:
        """Answer matching requests with this data, whatever HTTP method they use."""
        with self._report.step(Step.MOCK.format(url=url)):
            self._report.attach_json(url, data)
            self._page.route(url, lambda route: route.fulfill(status=status, json=data))

    def stop_mocking(self, url: str) -> None:
        """Let matching requests reach the site again."""
        self._page.unroute(url)

    def mock_no_answer(self, url: str) -> None:
        """Break the connection of matching requests."""
        with self._report.step(Step.MOCK_NO_ANSWER.format(url=url)):
            self._page.route(url, lambda route: route.abort())

    def hold_first(self, url: str) -> HeldRequest:
        """Hold back the answer to the next matching request only.

        Later ones reach the mock that was set before this, or else the site.
        """
        held = HeldRequest(self._page)
        with self._report.step(Step.HOLD.format(url=url)):
            self._page.route(url, held.hold, times=1)
        return held

    @contextmanager
    def hold_until_second(self, url: str) -> Iterator[None]:
        """Let the first two matching requests of the ``with`` block reach the site together.

        The first one waits for the second, but only for a limited time.
        """
        held: list[Route] = []
        arrived: list[Request] = []

        def is_second(request: Request) -> bool:
            return any(
                request != route.request
                and (request.method, request.url) == (route.request.method, route.request.url)
                for route in held
            )

        def notice(request: Request) -> None:
            if is_second(request):
                arrived.append(request)

        with self._report.step(Step.HOLD.format(url=url)):
            self._page.route(url, held.append, times=1)
            self._page.on("request", notice)
            try:
                yield
                if not arrived:
                    with suppress(BrowserTimeoutError):
                        self._page.wait_for_event("request", is_second, timeout=self._patience)
            finally:
                self._page.remove_listener("request", notice)
                for route in held:
                    route.fallback()

    def allow_only(self, allowed: Collection[AllowedChange], environment: Environment) -> list[str]:
        """Stop every other request that could change something, in every tab of the test.

        Mocks go first, whether they are set before or after this. Returns a list that grows
        with each stopped request to the site itself, so a test can fail because of it.
        """
        guard = ChangeGuard(environment, allowed)
        # A tab's own routes, which the mocks are, always go before those of the context.
        self._page.context.route(UrlPattern.ANY, guard.decide)
        return guard.stopped

    def record_changes(self, api_url: str) -> list[str]:
        """Return a list that grows with each request that could change something in an API.

        Each entry is a method and a path, without the data.
        """
        sent: list[str] = []

        def record(request: Request) -> None:
            if request.url.startswith(api_url) and request.method not in READING_METHODS:
                sent.append(f"{request.method} {request.url.removeprefix(api_url)}")

        self._page.on("request", record)
        return sent

    @contextmanager
    def capture(self, site_url: str) -> Iterator[list[Exchange]]:
        """Catch the traffic between the page and an address during the ``with`` block.

        The list grows with each answer or broken connection, and is attached to the report.
        Wait inside the block for what the traffic causes, or late answers are missed.
        """
        traffic: list[Exchange] = []

        def catch(request: Request, status: int | None) -> None:
            if request.url.startswith(site_url):
                path = urlsplit(request.url.removeprefix(site_url)).path
                traffic.append(Exchange(method=request.method, path=path, status=status))

        def answered(response: Response) -> None:
            catch(response.request, response.status)

        def failed(request: Request) -> None:
            catch(request, None)

        with self._report.step(Step.CAPTURE.format(url=site_url)):
            self._page.on("response", answered)
            self._page.on("requestfailed", failed)
            try:
                yield traffic
            finally:
                self._page.remove_listener("response", answered)
                self._page.remove_listener("requestfailed", failed)
                self._report.attach_json(
                    Step.CAPTURE.format(url=site_url), [asdict(exchange) for exchange in traffic]
                )

    def expect_response(self, url: str) -> AbstractContextManager[AwaitedResponse]:
        """Wait for a matching response to whatever happens inside the ``with`` block."""
        return self._page.expect_response(url)

    def expect_request(self, url: str) -> AbstractContextManager[AwaitedRequest]:
        """Wait for a matching request from whatever happens inside the ``with`` block."""
        return self._page.expect_request(url)

    def expect_no_answer(self, path: str) -> AbstractContextManager[AwaitedRequest]:
        """Wait for a request to this path whose connection breaks inside the ``with`` block."""
        return self._page.expect_event("requestfailed", lambda request: path in request.url)
