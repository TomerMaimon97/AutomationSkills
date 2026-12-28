"""UI tests of the confirmation of a SauceDemo order."""

import pytest

from resources.messages import Check
from resources.names import Defect
from resources.test_data.saucedemo.checkout_details_page import CUSTOMER
from src.pages.saucedemo_pages import SauceDemoPages
from utilities.known_defect import KnownDefect
from utilities.verifications.verify import Verify


@pytest.mark.prod_safe
@pytest.mark.requires_feature("cart", "checkout")
@pytest.mark.testcase("TC-0275")
@pytest.mark.requirement("CHECKOUT-06")
@pytest.mark.usefixtures("sauce_signed_in")
def test_empty_cart_cannot_be_ordered(sauce: SauceDemoPages) -> None:
    # A failure before KnownDefect may mean that the shop now stops an empty cart earlier.
    sauce.inventory.open_cart()
    Verify.element(sauce.cart.checkout, Check.CHECKOUT_BUTTON).is_visible()
    Verify.element(sauce.cart.product_names, Check.PRODUCT_NAMES).has_count(0)
    sauce.cart.checkout.click()
    sauce.checkout_details.enter(CUSTOMER)
    sauce.checkout_overview.finish()

    # Without this wait, the check below could pass before the next page is there.
    finish_button = sauce.checkout_overview.finish_button
    Verify.element(finish_button, Check.FINISH_BUTTON).has_count(0)
    with KnownDefect(Defect.SAUCE_EMPTY_CART):
        Verify.element(sauce.checkout_complete.thank_you, Check.THANK_YOU).has_count(0)
