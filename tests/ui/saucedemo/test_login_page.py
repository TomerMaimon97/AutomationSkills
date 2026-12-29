"""UI tests of the SauceDemo sign-in page."""

from collections.abc import Callable

import pytest

from resources.messages import Check
from resources.test_data.saucedemo.inventory_page import INVENTORY_TITLE
from resources.test_data.saucedemo.login_page import (
    REFUSED_SIGN_INS,
    SIGN_IN_REQUIRED,
    STANDARD_USER,
)
from resources.types.saucedemo.login_page import RefusedSignIn
from src.pages.base.base_page import BasePage
from tests.fixtures.saucedemo_manager import SauceDemoManager
from utilities.verifications.verify import Verify


@pytest.mark.smoke
@pytest.mark.prod_safe
@pytest.mark.testcase("TC-0266")
def test_standard_user_opens_the_products(sauce: SauceDemoManager) -> None:
    """A standard user signs in and sees the products."""
    sauce.ui.login.open()
    sauce.ui.login.sign_in(STANDARD_USER)

    Verify.page(sauce.ui.page).is_at(sauce.ui.inventory.path)
    Verify.element(sauce.ui.inventory.title, Check.PAGE_TITLE).has_texts([INVENTORY_TITLE])
    Verify.element(sauce.ui.inventory.product_names.first, Check.PRODUCTS).is_visible()


@pytest.mark.prod_safe
@pytest.mark.testcase("TC-0267")
@pytest.mark.parametrize("refused", REFUSED_SIGN_INS, ids=[case.name for case in REFUSED_SIGN_INS])
def test_refused_sign_in_shows_the_reason(sauce: SauceDemoManager, refused: RefusedSignIn) -> None:
    """A sign-in that is refused shows the reason, and stays on the login page."""
    sauce.ui.login.open()
    sauce.ui.login.sign_in(refused.user)

    Verify.element(sauce.ui.login.error, Check.ERROR).has_texts([refused.reason])
    Verify.page(sauce.ui.page).is_at(sauce.ui.login.path)


@pytest.mark.security
@pytest.mark.prod_safe
@pytest.mark.testcase("TC-0268")
@pytest.mark.parametrize(
    "choose",
    [
        lambda sauce: sauce.ui.inventory,
        lambda sauce: sauce.ui.cart,
        lambda sauce: sauce.ui.checkout_details,
        lambda sauce: sauce.ui.checkout_complete,
    ],
    ids=["products", "cart", "checkout-details", "checkout-complete"],
)
def test_shop_pages_need_a_sign_in(
    sauce: SauceDemoManager, choose: Callable[[SauceDemoManager], BasePage]
) -> None:
    """A shop page that is opened without signing in leads back to the login page."""
    shop_page = choose(sauce)

    shop_page.open()

    reason = SIGN_IN_REQUIRED.format(path=shop_page.path)
    Verify.element(sauce.ui.login.error, Check.ERROR).has_texts([reason])
    Verify.page(sauce.ui.page).is_at(sauce.ui.login.path)


@pytest.mark.security
@pytest.mark.prod_safe
@pytest.mark.testcase("TC-0269")
@pytest.mark.usefixtures("sauce_signed_in")
def test_logging_out_closes_the_shop(sauce: SauceDemoManager) -> None:
    """After logging out, the shop asks for a new sign-in.

    Flow: log out, open the products by their address, land on the login page with the reason.
    """
    sauce.ui.inventory.log_out()
    Verify.page(sauce.ui.page).is_at(sauce.ui.login.path)
    Verify.element(sauce.ui.login.submit, Check.SIGN_IN_BUTTON).is_visible()

    sauce.ui.inventory.open()

    reason = SIGN_IN_REQUIRED.format(path=sauce.ui.inventory.path)
    Verify.element(sauce.ui.login.error, Check.ERROR).has_texts([reason])
    Verify.page(sauce.ui.page).is_at(sauce.ui.login.path)
