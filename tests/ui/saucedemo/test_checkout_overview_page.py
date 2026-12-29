"""UI tests of the overview of a SauceDemo order."""

import pytest

from resources.messages import Check
from resources.test_data.saucedemo.checkout_complete_page import THANK_YOU
from resources.test_data.saucedemo.checkout_details_page import CUSTOMER
from tests.fixtures.saucedemo_manager import SauceDemoManager
from utilities.verifications.verify import Verify


@pytest.mark.smoke
@pytest.mark.prod_safe
@pytest.mark.testcase("TC-0273")
@pytest.mark.usefixtures("sauce_signed_in")
def test_order_adds_up_and_empties_the_cart(sauce: SauceDemoManager) -> None:
    """An order adds up its products and tax, and the cart is empty afterwards.

    Flow: buy two products, check the overview, finish the order, then open the cart.
    """
    products = sauce.ui.inventory.products()[:2]
    for product in products:
        sauce.ui.inventory.add(product)
    sauce.ui.inventory.open_cart()
    sauce.ui.cart.checkout.click()
    sauce.ui.checkout_details.enter(CUSTOMER)

    # The overview lists both products, and its total is their prices plus tax.
    overview = sauce.ui.checkout_overview
    names = [product.name for product in products]
    Verify.page(overview.page).is_at(sauce.ui.checkout_overview.path)
    Verify.element(overview.product_names, Check.PRODUCT_NAMES).has_texts(names)
    prices = sum(product.price for product in products)
    Verify.value(overview.item_total, Check.ITEM_TOTAL).equals(prices)
    Verify.value(overview.total, Check.ORDER_TOTAL).equals(overview.item_total + overview.tax)

    overview.finish()

    complete = sauce.ui.checkout_complete
    Verify.element(complete.thank_you, Check.THANK_YOU).has_texts([THANK_YOU])
    Verify.element(complete.cart_number, Check.CART_NUMBER).has_count(0)
    # The cart itself is empty too, not only its number in the header.
    complete.open_cart()
    Verify.element(sauce.ui.cart.checkout, Check.CHECKOUT_BUTTON).is_visible()
    Verify.element(sauce.ui.cart.product_names, Check.PRODUCT_NAMES).has_count(0)
