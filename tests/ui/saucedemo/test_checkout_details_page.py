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
from tests.fixtures.saucedemo_manager import SauceDemoManager
from utilities.verifications.verify import Verify


@pytest.mark.prod_safe
@pytest.mark.testcase("TC-0274")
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
    sauce: SauceDemoManager, customer: Customer, reason: str
) -> None:
    sauce.ui.inventory.add(sauce.ui.inventory.products()[0])
    sauce.ui.inventory.open_cart()
    sauce.ui.cart.checkout.click()
    sauce.ui.checkout_details.enter(customer)

    Verify.element(sauce.ui.checkout_details.error, Check.ERROR).has_texts([reason])
    Verify.page(sauce.ui.page).is_at(sauce.ui.checkout_details.path)
