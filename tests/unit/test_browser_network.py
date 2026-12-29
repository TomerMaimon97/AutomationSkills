"""Tests of the guard that keeps tests from changing a live site."""

from typing import Any, cast
from unittest.mock import MagicMock

import pytest

from resources.names import READING_METHODS, UrlPattern
from resources.test_data.guard import (
    ALLOWED_REQUESTS,
    ANALYTICS_URL,
    SITE,
    STOPPED_REQUESTS,
    THIRD_PARTY_REQUESTS,
)
from resources.test_data.products import OTHER_ERROR
from resources.test_data.toolshop.checkout_page import ALLOWED_CHANGES
from resources.types.fake_browser import FakeRequest, FakeRoute, FakeTab
from src.pages.toolshop.checkout_page import CheckoutPage
from tests.fixtures.toolshop_manager import ToolshopManager
from utilities.integrations.playwright_utils.playwright_errors import BrowserTimeoutError
from utilities.integrations.playwright_utils.playwright_network import BrowserNetwork
from utilities.integrations.playwright_utils.playwright_page import BrowserPage
from utilities.verifications.verify import Verify


@pytest.fixture
def page() -> FakeTab:
    """Replace the browser tab, so that these tests need no browser."""
    return FakeTab()


@pytest.fixture
def browser_page() -> BrowserPage:
    """Replace the page on which the checkout page looks for its elements."""
    return cast("BrowserPage", MagicMock(spec=BrowserPage))


@pytest.fixture
def stopped(page: FakeTab) -> list[str]:
    """Guard the tab as the checkout tests do, and return the requests that fail a test."""
    return BrowserNetwork(cast("Any", page)).allow_only(ALLOWED_CHANGES, SITE)


@pytest.mark.parametrize(("method", "url"), STOPPED_REQUESTS)
def test_other_changes_of_the_shop_are_stopped_and_reported(
    page: FakeTab, stopped: list[str], method: str, url: str
) -> None:
    """A request that would change the shop is stopped, and reported so that the test fails."""
    route = page.send(method, url)

    Verify.value((route.stopped, route.passed_on, route.answered)).equals((True, False, False))
    Verify.value(stopped).equals([f"{method} {url}"])


@pytest.mark.parametrize(("method", "url"), THIRD_PARTY_REQUESTS)
def test_changes_of_other_hosts_are_stopped_silently(
    page: FakeTab, stopped: list[str], method: str, url: str
) -> None:
    """A request that would change another host is stopped, but does not fail the test."""
    route = page.send(method, url)

    Verify.value((route.stopped, route.passed_on, route.answered)).equals((True, False, False))
    Verify.value(stopped).equals([])


@pytest.mark.parametrize(("method", "url"), ALLOWED_REQUESTS)
def test_allowed_changes_get_their_answer(
    page: FakeTab, stopped: list[str], method: str, url: str
) -> None:
    """A change that is allowed gets its answer."""
    route = page.send(method, url)

    Verify.value((route.stopped, route.answered)).equals((False, True))
    Verify.value(stopped).equals([])


@pytest.mark.parametrize("status", [301, 302, 307, 308])
def test_redirect_of_an_allowed_change_is_stopped(
    page: FakeTab, stopped: list[str], status: int
) -> None:
    """An allowed change that leads to another address is stopped and reported."""
    method, url = ALLOWED_REQUESTS[0]

    route = page.send(method, url, status)

    Verify.value((route.stopped, route.answered)).equals((True, False))
    Verify.value(stopped).equals([f"{method} {url}"])


@pytest.mark.parametrize("method", sorted(READING_METHODS))
def test_reading_is_passed_on(page: FakeTab, stopped: list[str], method: str) -> None:
    """A request that only reads is passed on."""
    route = page.send(method, STOPPED_REQUESTS[0][1])

    Verify.value((route.stopped, route.passed_on)).equals((False, True))
    Verify.value(stopped).equals([])


@pytest.mark.usefixtures("checkout_page")
def test_checkout_page_is_guarded(page: FakeTab) -> None:
    """The checkout page fixture guards the browser on a public site."""
    # A request to the shop itself would fail this test when the fixture ends.
    Verify.value(page.send("POST", ANALYTICS_URL).stopped).equals(expected=True)


def test_checkout_of_the_manager_is_guarded(page: FakeTab, toolshop: ToolshopManager) -> None:
    """The checkout of the site's manager gets its guard when it is first used."""
    Verify.value(page.decide).equals(None)

    Verify.value(toolshop.checkout.path).equals(CheckoutPage.path)

    Verify.value(page.send("POST", ANALYTICS_URL).stopped).equals(expected=True)


@pytest.mark.private_only
def test_checkout_page_of_a_private_copy_is_free(
    page: FakeTab, checkout_page: CheckoutPage
) -> None:
    """On a private copy the checkout has no guard, because orders are allowed there."""
    Verify.value(checkout_page.path).equals(CheckoutPage.path)
    Verify.value(page.decide).equals(None)


def test_held_request_goes_on_when_the_second_arrives() -> None:
    """A request that is held back goes on as soon as the second one arrives."""
    tab = MagicMock()
    first, second = (FakeRequest(method="POST", post_data=text) for text in ("1", "2"))
    route = FakeRoute(first)

    with BrowserNetwork(tab).hold_until_second(UrlPattern.CARTS):
        tab.route.call_args.args[1](route)
        Verify.value(route.passed_on).equals(expected=False)
        tab.on.call_args.args[1](second)

    Verify.value(route.passed_on).equals(expected=True)
    Verify.value(tab.wait_for_event.called).equals(expected=False)


def test_held_request_goes_on_when_no_second_arrives() -> None:
    """A request that is held back goes on after a while, even without a second one."""
    tab = MagicMock()
    route = FakeRoute(FakeRequest(method="POST"))

    with BrowserNetwork(tab).hold_until_second(UrlPattern.CARTS):
        tab.route.call_args.args[1](route)

    # A wait without a limit would never end.
    Verify.value(tab.wait_for_event.call_args.kwargs["timeout"]).differs_from(None)
    Verify.value(route.passed_on).equals(expected=True)


def test_error_while_a_request_is_held_is_not_hidden() -> None:
    """An error while a request is held back is still reported, and the request goes on."""
    tab = MagicMock()
    route = FakeRoute(FakeRequest(method="POST"))
    tab.route.side_effect = lambda _url, hold, **_: hold(route)

    with (
        pytest.raises(BrowserTimeoutError, match=OTHER_ERROR),
        BrowserNetwork(tab).hold_until_second(UrlPattern.CARTS),
    ):
        raise BrowserTimeoutError(OTHER_ERROR)

    Verify.value(route.passed_on).equals(expected=True)
