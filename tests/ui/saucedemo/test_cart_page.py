"""UI tests of the SauceDemo cart."""

import pytest

from resources.messages import Check
from tests.fixtures.saucedemo_manager import SauceDemoManager
from utilities.verifications.verify import Verify


@pytest.mark.prod_safe
@pytest.mark.testcase("TC-0272")
@pytest.mark.usefixtures("sauce_signed_in")
def test_cart_keeps_exactly_the_chosen_products(sauce: SauceDemoManager) -> None:
    """The cart holds exactly the chosen products, also after shopping on or loading the page again.

    Flow: add two products, remove one in the cart, go back to the shop, reload, open the cart.
    """
    cart = sauce.ui.cart
    # Two different prices, so that a mix-up between them would show.
    first, second = sauce.ui.inventory.products()[:2]
    Verify.value(first.price, Check.PRODUCT_PRICES).differs_from(second.price)

    sauce.ui.inventory.add(first)
    sauce.ui.inventory.add(second)
    sauce.ui.inventory.open_cart()
    Verify.page(sauce.ui.page).is_at(cart.path)
    Verify.element(cart.product_names, Check.PRODUCT_NAMES).has_texts([first.name, second.name])
    Verify.element(cart.product_prices, Check.PRODUCT_PRICES).has_texts(
        [first.price_text, second.price_text]
    )
    Verify.element(cart.quantities, Check.QUANTITIES).has_texts(["1", "1"])
    Verify.element(cart.cart_number, Check.CART_NUMBER).has_texts(["2"])

    cart.remove(first)
    Verify.page(sauce.ui.page).is_at(cart.path)
    Verify.element(cart.product_names, Check.PRODUCT_NAMES).has_texts([second.name])
    Verify.element(cart.product_prices, Check.PRODUCT_PRICES).has_texts([second.price_text])
    Verify.element(cart.quantities, Check.QUANTITIES).has_texts(["1"])
    Verify.element(cart.cart_number, Check.CART_NUMBER).has_texts(["1"])

    cart.continue_shopping.click()
    Verify.page(sauce.ui.page).is_at(sauce.ui.inventory.path)
    Verify.element(sauce.ui.inventory.cart_number, Check.CART_NUMBER).has_texts(["1"])

    # Opening the address loads the page anew, as reloading does.
    sauce.ui.inventory.open()
    Verify.element(sauce.ui.inventory.cart_number, Check.CART_NUMBER).has_texts(["1"])

    sauce.ui.inventory.open_cart()
    Verify.page(sauce.ui.page).is_at(cart.path)
    Verify.element(cart.product_names, Check.PRODUCT_NAMES).has_texts([second.name])
    Verify.element(cart.product_prices, Check.PRODUCT_PRICES).has_texts([second.price_text])
    Verify.element(cart.quantities, Check.QUANTITIES).has_texts(["1"])
    Verify.element(cart.cart_number, Check.CART_NUMBER).has_texts(["1"])
