"""UI tests of the SauceDemo sign-in page."""

import pytest

from resources.messages import Check
from resources.test_data.saucedemo.inventory_page import INVENTORY_TITLE
from resources.test_data.saucedemo.login_page import (
    LOCKED_OUT,
    LOCKED_OUT_USER,
    NO_MATCH,
    NO_PASSWORD_USER,
    NO_USERNAME_USER,
    PASSWORD_REQUIRED,
    SIGN_IN_REQUIRED,
    STANDARD_USER,
    USERNAME_REQUIRED,
    WRONG_PASSWORD_USER,
)
from resources.types.saucedemo.login_page import User
from src.frontend.pages.saucedemo.cart_page import CartPage
from src.frontend.pages.saucedemo.checkout_complete_page import CheckoutCompletePage
from src.frontend.pages.saucedemo.checkout_details_page import CheckoutDetailsPage
from src.frontend.pages.saucedemo.inventory_page import InventoryPage
from src.frontend.pages.saucedemo.login_page import LoginPage
from src.frontend.pages.saucedemo.shop_page import ShopPage
from utilities.integrations.playwright_utils.playwright_page import BrowserPage
from utilities.verifications.verify import Verify


@pytest.mark.smoke
@pytest.mark.prod_safe
@pytest.mark.requires_feature("login", "products")
@pytest.mark.testcase("TC-0266")
@pytest.mark.requirement("LOGIN-01")
def test_standard_user_opens_the_products(
    browser_page: BrowserPage, sauce_login_page: LoginPage
) -> None:
    inventory_page = InventoryPage(browser_page)
    sauce_login_page.open()
    sauce_login_page.sign_in(STANDARD_USER)

    Verify.page(browser_page).is_at(InventoryPage.path)
    Verify.element(inventory_page.title, Check.PAGE_TITLE).has_texts([INVENTORY_TITLE])
    Verify.element(inventory_page.product_names.first, Check.PRODUCTS).is_visible()


@pytest.mark.prod_safe
@pytest.mark.requires_feature("login")
@pytest.mark.testcase("TC-0267")
@pytest.mark.requirement("LOGIN-02", "LOGIN-03", "LOGIN-04")
@pytest.mark.parametrize(
    ("user", "reason"),
    [
        pytest.param(LOCKED_OUT_USER, LOCKED_OUT, id="locked-out"),
        pytest.param(WRONG_PASSWORD_USER, NO_MATCH, id="wrong-password"),
        pytest.param(NO_USERNAME_USER, USERNAME_REQUIRED, id="no-username"),
        pytest.param(NO_PASSWORD_USER, PASSWORD_REQUIRED, id="no-password"),
    ],
)
def test_refused_sign_in_shows_the_reason(
    sauce_login_page: LoginPage, user: User, reason: str
) -> None:
    sauce_login_page.open()
    sauce_login_page.sign_in(user)

    Verify.element(sauce_login_page.error, Check.ERROR).has_texts([reason])
    Verify.page(sauce_login_page.page).is_at(LoginPage.path)


@pytest.mark.security
@pytest.mark.prod_safe
@pytest.mark.requires_feature("login", "products", "cart", "checkout")
@pytest.mark.testcase("TC-0268")
@pytest.mark.requirement("LOGIN-05")
@pytest.mark.parametrize(
    "shop_page",
    [InventoryPage, CartPage, CheckoutDetailsPage, CheckoutCompletePage],
    ids=["products", "cart", "checkout-details", "checkout-complete"],
)
def test_shop_pages_need_a_sign_in(
    browser_page: BrowserPage, sauce_login_page: LoginPage, shop_page: type[ShopPage]
) -> None:
    shop_page(browser_page).open()

    reason = SIGN_IN_REQUIRED.format(path=shop_page.path)
    Verify.element(sauce_login_page.error, Check.ERROR).has_texts([reason])
    Verify.page(browser_page).is_at(LoginPage.path)


@pytest.mark.security
@pytest.mark.prod_safe
@pytest.mark.requires_feature("login", "products")
@pytest.mark.testcase("TC-0269")
@pytest.mark.requirement("LOGIN-06")
def test_logging_out_closes_the_shop(
    sauce_login_page: LoginPage, sauce_inventory_page: InventoryPage
) -> None:
    sauce_inventory_page.log_out()
    Verify.page(sauce_login_page.page).is_at(LoginPage.path)
    Verify.element(sauce_login_page.submit, Check.SIGN_IN_BUTTON).is_visible()

    sauce_inventory_page.open()

    reason = SIGN_IN_REQUIRED.format(path=InventoryPage.path)
    Verify.element(sauce_login_page.error, Check.ERROR).has_texts([reason])
    Verify.page(sauce_login_page.page).is_at(LoginPage.path)
