"""UI tests of the confirmation of a SauceDemo order."""

import pytest

from resources.messages import Check
from resources.names import Defect
from resources.test_data.saucedemo.checkout_details_page import CUSTOMER
from tests.fixtures.saucedemo_manager import SauceDemoManager
from utilities.known_defect import KnownDefect
from utilities.verifications.verify import Verify


@pytest.mark.prod_safe
@pytest.mark.testcase("TC-0275")
@pytest.mark.usefixtures("sauce_signed_in")
def test_empty_cart_cannot_be_ordered(sauce: SauceDemoManager) -> None:
    """An order cannot be finished without products.

    Flow: go through the whole checkout with an empty cart, then look for the confirmation.
    """
    # A failure before KnownDefect may mean that the shop now stops an empty cart earlier.
    sauce.ui.inventory.open_cart()
    Verify.element(sauce.ui.cart.checkout, Check.CHECKOUT_BUTTON).is_visible()
    Verify.element(sauce.ui.cart.product_names, Check.PRODUCT_NAMES).has_count(0)
    sauce.ui.cart.checkout.click()
    sauce.ui.checkout_details.enter(CUSTOMER)
    sauce.ui.checkout_overview.finish()

    # Without this wait, the check below could pass before the next page is there.
    finish_button = sauce.ui.checkout_overview.finish_button
    Verify.element(finish_button, Check.FINISH_BUTTON).has_count(0)
    # Known bug: the shop confirms the empty order.
    with KnownDefect(Defect.SAUCE_EMPTY_CART):
        Verify.element(sauce.ui.checkout_complete.thank_you, Check.THANK_YOU).has_count(0)
