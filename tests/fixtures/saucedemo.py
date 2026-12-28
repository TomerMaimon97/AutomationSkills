"""Fixtures for the SauceDemo pages."""

import pytest

from resources.test_data.saucedemo.login_page import STANDARD_USER
from src.pages.saucedemo_pages import SauceDemoPages
from utilities.integrations.playwright_utils.playwright_page import BrowserPage
from utilities.verifications.verify import Verify


@pytest.fixture
def sauce(browser_page: BrowserPage) -> SauceDemoPages:
    """Return the pages of SauceDemo in the test's browser tab, not opened yet."""
    return SauceDemoPages(browser_page)


@pytest.fixture
def sauce_signed_in(sauce: SauceDemoPages) -> None:
    """Sign in as the standard user, which opens the product list."""
    sauce.login.open()
    sauce.login.sign_in(STANDARD_USER)
    Verify.page(sauce.page).is_at(sauce.inventory.path)
