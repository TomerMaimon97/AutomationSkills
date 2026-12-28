"""Tests of the guard that keeps tests from changing a live site."""

from typing import Any, cast
from unittest.mock import MagicMock

import pytest

from resources.names import READING_METHODS
from resources.test_data.guard import (
    ALLOWED_REQUESTS,
    ANALYTICS_URL,
    SITE,
    STOPPED_REQUESTS,
    THIRD_PARTY_REQUESTS,
)
from resources.test_data.toolshop.checkout_page import ALLOWED_CHANGES
from resources.types.fake_browser import FakeTab
from src.pages.toolshop.checkout_page import CheckoutPage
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
    route = page.send(method, url)

    Verify.value((route.stopped, route.passed_on, route.answered)).equals((True, False, False))
    Verify.value(stopped).equals([f"{method} {url}"])


@pytest.mark.parametrize(("method", "url"), THIRD_PARTY_REQUESTS)
def test_changes_of_other_hosts_are_stopped_silently(
    page: FakeTab, stopped: list[str], method: str, url: str
) -> None:
    route = page.send(method, url)

    Verify.value((route.stopped, route.passed_on, route.answered)).equals((True, False, False))
    Verify.value(stopped).equals([])


@pytest.mark.parametrize(("method", "url"), ALLOWED_REQUESTS)
def test_allowed_changes_get_their_answer(
    page: FakeTab, stopped: list[str], method: str, url: str
) -> None:
    route = page.send(method, url)

    Verify.value((route.stopped, route.answered)).equals((False, True))
    Verify.value(stopped).equals([])


@pytest.mark.parametrize("status", [301, 302, 307, 308])
def test_redirect_of_an_allowed_change_is_stopped(
    page: FakeTab, stopped: list[str], status: int
) -> None:
    method, url = ALLOWED_REQUESTS[0]

    route = page.send(method, url, status)

    Verify.value((route.stopped, route.answered)).equals((True, False))
    Verify.value(stopped).equals([f"{method} {url}"])


@pytest.mark.parametrize("method", sorted(READING_METHODS))
def test_reading_is_passed_on(page: FakeTab, stopped: list[str], method: str) -> None:
    route = page.send(method, STOPPED_REQUESTS[0][1])

    Verify.value((route.stopped, route.passed_on)).equals((False, True))
    Verify.value(stopped).equals([])


@pytest.mark.usefixtures("checkout_page")
def test_checkout_page_is_guarded(page: FakeTab) -> None:
    # A request to the shop itself would fail this test when the fixture ends.
    Verify.value(page.send("POST", ANALYTICS_URL).stopped).equals(expected=True)


@pytest.mark.private_only
def test_checkout_page_of_a_private_copy_is_free(
    page: FakeTab, checkout_page: CheckoutPage
) -> None:
    Verify.value(checkout_page.path).equals(CheckoutPage.path)
    Verify.value(page.decide).equals(None)
