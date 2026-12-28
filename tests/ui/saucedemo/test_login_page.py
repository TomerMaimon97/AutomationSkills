"""UI tests of the SauceDemo sign-in page."""

from collections.abc import Callable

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
from src.pages.base.base_page import BasePage
from src.pages.saucedemo_pages import SauceDemoPages
from utilities.verifications.verify import Verify


@pytest.mark.smoke
@pytest.mark.prod_safe
@pytest.mark.requires_feature("login", "products")
@pytest.mark.testcase("TC-0266")
@pytest.mark.requirement("LOGIN-01")
def test_standard_user_opens_the_products(sauce: SauceDemoPages) -> None:
    sauce.login.open()
    sauce.login.sign_in(STANDARD_USER)

    Verify.page(sauce.page).is_at(sauce.inventory.path)
    Verify.element(sauce.inventory.title, Check.PAGE_TITLE).has_texts([INVENTORY_TITLE])
    Verify.element(sauce.inventory.product_names.first, Check.PRODUCTS).is_visible()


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
def test_refused_sign_in_shows_the_reason(sauce: SauceDemoPages, user: User, reason: str) -> None:
    sauce.login.open()
    sauce.login.sign_in(user)

    Verify.element(sauce.login.error, Check.ERROR).has_texts([reason])
    Verify.page(sauce.page).is_at(sauce.login.path)


@pytest.mark.security
@pytest.mark.prod_safe
@pytest.mark.requires_feature("login", "products", "cart", "checkout")
@pytest.mark.testcase("TC-0268")
@pytest.mark.requirement("LOGIN-05")
@pytest.mark.parametrize(
    "choose",
    [
        lambda sauce: sauce.inventory,
        lambda sauce: sauce.cart,
        lambda sauce: sauce.checkout_details,
        lambda sauce: sauce.checkout_complete,
    ],
    ids=["products", "cart", "checkout-details", "checkout-complete"],
)
def test_shop_pages_need_a_sign_in(
    sauce: SauceDemoPages, choose: Callable[[SauceDemoPages], BasePage]
) -> None:
    shop_page = choose(sauce)

    shop_page.open()

    reason = SIGN_IN_REQUIRED.format(path=shop_page.path)
    Verify.element(sauce.login.error, Check.ERROR).has_texts([reason])
    Verify.page(sauce.page).is_at(sauce.login.path)


@pytest.mark.security
@pytest.mark.prod_safe
@pytest.mark.requires_feature("login", "products")
@pytest.mark.testcase("TC-0269")
@pytest.mark.requirement("LOGIN-06")
@pytest.mark.usefixtures("sauce_signed_in")
def test_logging_out_closes_the_shop(sauce: SauceDemoPages) -> None:
    sauce.inventory.log_out()
    Verify.page(sauce.page).is_at(sauce.login.path)
    Verify.element(sauce.login.submit, Check.SIGN_IN_BUTTON).is_visible()

    sauce.inventory.open()

    reason = SIGN_IN_REQUIRED.format(path=sauce.inventory.path)
    Verify.element(sauce.login.error, Check.ERROR).has_texts([reason])
    Verify.page(sauce.page).is_at(sauce.login.path)
