"""UI tests of the customer details of a SauceDemo order."""

import pytest

from resources.messages import Check
from resources.test_data.saucedemo.checkout_details_page import (
    FIRST_NAME_REQUIRED,
    LAST_NAME_REQUIRED,
    NO_FIRST_NAME,
    NO_LAST_NAME,
    NO_POSTAL_CODE,
    POSTAL_CODE_REQUIRED,
)
from resources.types.saucedemo.checkout_details_page import Customer
from src.pages.saucedemo_pages import SauceDemoPages
from utilities.verifications.verify import Verify


@pytest.mark.prod_safe
@pytest.mark.requires_feature("products", "cart", "checkout")
@pytest.mark.testcase("TC-0274")
@pytest.mark.requirement("CHECKOUT-01")
@pytest.mark.parametrize(
    ("customer", "reason"),
    [
        pytest.param(NO_FIRST_NAME, FIRST_NAME_REQUIRED, id="first-name"),
        pytest.param(NO_LAST_NAME, LAST_NAME_REQUIRED, id="last-name"),
        pytest.param(NO_POSTAL_CODE, POSTAL_CODE_REQUIRED, id="postal-code"),
    ],
)
@pytest.mark.usefixtures("sauce_signed_in")
def test_missing_customer_detail_is_named(
    sauce: SauceDemoPages, customer: Customer, reason: str
) -> None:
    sauce.inventory.add(sauce.inventory.products()[0])
    sauce.inventory.open_cart()
    sauce.cart.checkout.click()
    sauce.checkout_details.enter(customer)

    Verify.element(sauce.checkout_details.error, Check.ERROR).has_texts([reason])
    Verify.page(sauce.page).is_at(sauce.checkout_details.path)
