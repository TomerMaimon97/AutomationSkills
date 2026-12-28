"""UI tests of the confirmation of a SauceDemo order."""

import pytest

from resources.messages import Check
from resources.names import Defect
from resources.test_data.saucedemo.checkout_details_page import CUSTOMER
from src.frontend.pages.saucedemo.cart_page import CartPage
from src.frontend.pages.saucedemo.checkout_complete_page import CheckoutCompletePage
from src.frontend.pages.saucedemo.checkout_details_page import CheckoutDetailsPage
from src.frontend.pages.saucedemo.checkout_overview_page import CheckoutOverviewPage
from src.frontend.pages.saucedemo.inventory_page import InventoryPage
from utilities.known_defect import KnownDefect
from utilities.verifications.verify import Verify


@pytest.mark.prod_safe
@pytest.mark.requires_feature("cart", "checkout")
@pytest.mark.testcase("TC-0275")
@pytest.mark.requirement("CHECKOUT-06")
def test_empty_cart_cannot_be_ordered(
    sauce_inventory_page: InventoryPage,
    sauce_cart_page: CartPage,
    sauce_checkout_details_page: CheckoutDetailsPage,
    sauce_checkout_overview_page: CheckoutOverviewPage,
    sauce_checkout_complete_page: CheckoutCompletePage,
) -> None:
    # A failure before KnownDefect may mean that the shop now stops an empty cart earlier.
    sauce_inventory_page.open_cart()
    Verify.element(sauce_cart_page.checkout, Check.CHECKOUT_BUTTON).is_visible()
    Verify.element(sauce_cart_page.product_names, Check.PRODUCT_NAMES).has_count(0)
    sauce_cart_page.checkout.click()
    sauce_checkout_details_page.enter(CUSTOMER)
    sauce_checkout_overview_page.finish()

    # Without this wait, the check below could pass before the next page is there.
    finish_button = sauce_checkout_overview_page.finish_button
    Verify.element(finish_button, Check.FINISH_BUTTON).has_count(0)
    with KnownDefect(Defect.SAUCE_EMPTY_CART):
        Verify.element(sauce_checkout_complete_page.thank_you, Check.THANK_YOU).has_count(0)
