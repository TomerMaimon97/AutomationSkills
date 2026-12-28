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
from src.frontend.pages.saucedemo.cart_page import CartPage
from src.frontend.pages.saucedemo.checkout_details_page import CheckoutDetailsPage
from src.frontend.pages.saucedemo.inventory_page import InventoryPage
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
def test_missing_customer_detail_is_named(
    sauce_inventory_page: InventoryPage,
    sauce_cart_page: CartPage,
    sauce_checkout_details_page: CheckoutDetailsPage,
    customer: Customer,
    reason: str,
) -> None:
    sauce_inventory_page.add(sauce_inventory_page.products()[0])
    sauce_inventory_page.open_cart()
    sauce_cart_page.checkout.click()
    sauce_checkout_details_page.enter(customer)

    Verify.element(sauce_checkout_details_page.error, Check.ERROR).has_texts([reason])
    Verify.page(sauce_checkout_details_page.page).is_at(CheckoutDetailsPage.path)
