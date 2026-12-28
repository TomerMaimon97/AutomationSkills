"""Fixtures for the SauceDemo pages. Their names start with the site, as Toolshop has some too."""

import pytest

from resources.test_data.saucedemo.login_page import STANDARD_USER
from src.frontend.pages.saucedemo.cart_page import CartPage
from src.frontend.pages.saucedemo.checkout_complete_page import CheckoutCompletePage
from src.frontend.pages.saucedemo.checkout_details_page import CheckoutDetailsPage
from src.frontend.pages.saucedemo.checkout_overview_page import CheckoutOverviewPage
from src.frontend.pages.saucedemo.inventory_page import InventoryPage
from src.frontend.pages.saucedemo.login_page import LoginPage
from utilities.integrations.playwright_utils.playwright_page import BrowserPage
from utilities.verifications.verify import Verify


@pytest.fixture
def sauce_login_page(browser_page: BrowserPage) -> LoginPage:
    """Return the sign-in page, not opened yet."""
    return LoginPage(browser_page)


@pytest.fixture
def sauce_cart_page(browser_page: BrowserPage) -> CartPage:
    """Return the cart, not opened yet."""
    return CartPage(browser_page)


@pytest.fixture
def sauce_checkout_details_page(browser_page: BrowserPage) -> CheckoutDetailsPage:
    """Return the customer details page, not opened yet."""
    return CheckoutDetailsPage(browser_page)


@pytest.fixture
def sauce_checkout_overview_page(browser_page: BrowserPage) -> CheckoutOverviewPage:
    """Return the order overview, not opened yet."""
    return CheckoutOverviewPage(browser_page)


@pytest.fixture
def sauce_checkout_complete_page(browser_page: BrowserPage) -> CheckoutCompletePage:
    """Return the order confirmation, not opened yet."""
    return CheckoutCompletePage(browser_page)


@pytest.fixture
def sauce_inventory_page(browser_page: BrowserPage, sauce_login_page: LoginPage) -> InventoryPage:
    """Return the product list, opened by signing in as the standard user."""
    sauce_login_page.open()
    sauce_login_page.sign_in(STANDARD_USER)
    Verify.page(browser_page).is_at(InventoryPage.path)
    return InventoryPage(browser_page)
