"""UI tests of the overview of a SauceDemo order."""

import pytest

from resources.messages import Check
from resources.test_data.saucedemo.checkout_complete_page import THANK_YOU
from resources.test_data.saucedemo.checkout_details_page import CUSTOMER
from src.pages.saucedemo_pages import SauceDemoPages
from utilities.verifications.verify import Verify


@pytest.mark.smoke
@pytest.mark.prod_safe
@pytest.mark.requires_feature("products", "cart", "checkout")
@pytest.mark.testcase("TC-0273")
@pytest.mark.requirement("CHECKOUT-02", "CHECKOUT-03", "CHECKOUT-04")
@pytest.mark.usefixtures("sauce_signed_in")
def test_order_adds_up_and_empties_the_cart(sauce: SauceDemoPages) -> None:
    products = sauce.inventory.products()[:2]
    for product in products:
        sauce.inventory.add(product)
    sauce.inventory.open_cart()
    sauce.cart.checkout.click()
    sauce.checkout_details.enter(CUSTOMER)

    overview = sauce.checkout_overview
    names = [product.name for product in products]
    Verify.page(overview.page).is_at(sauce.checkout_overview.path)
    Verify.element(overview.product_names, Check.PRODUCT_NAMES).has_texts(names)
    prices = sum(product.price for product in products)
    Verify.value(overview.item_total, Check.ITEM_TOTAL).equals(prices)
    Verify.value(overview.total, Check.ORDER_TOTAL).equals(overview.item_total + overview.tax)

    overview.finish()

    complete = sauce.checkout_complete
    Verify.element(complete.thank_you, Check.THANK_YOU).has_texts([THANK_YOU])
    Verify.element(complete.cart_number, Check.CART_NUMBER).has_count(0)
    complete.open_cart()
    Verify.element(sauce.cart.checkout, Check.CHECKOUT_BUTTON).is_visible()
    Verify.element(sauce.cart.product_names, Check.PRODUCT_NAMES).has_count(0)
