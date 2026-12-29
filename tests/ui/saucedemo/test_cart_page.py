"""UI tests of the SauceDemo cart."""

import pytest

from resources.messages import Check
from resources.types.saucedemo.inventory_page import Product
from tests.fixtures.saucedemo_manager import SauceDemoManager
from utilities.verifications.verify import Verify


def verify_cart_holds(sauce: SauceDemoManager, *products: Product) -> None:
    """Verify that the cart holds exactly these products, one of each."""
    cart = sauce.ui.cart
    Verify.page(sauce.ui.page).is_at(cart.path)
    names = [product.name for product in products]
    prices = [product.price_text for product in products]
    Verify.element(cart.product_names, Check.PRODUCT_NAMES).has_texts(names)
    Verify.element(cart.product_prices, Check.PRODUCT_PRICES).has_texts(prices)
    Verify.element(cart.quantities, Check.QUANTITIES).has_texts(["1"] * len(products))
    Verify.element(cart.cart_number, Check.CART_NUMBER).has_texts([str(len(products))])


@pytest.mark.prod_safe
@pytest.mark.testcase("TC-0272")
@pytest.mark.usefixtures("sauce_signed_in")
def test_cart_keeps_exactly_the_chosen_products(sauce: SauceDemoManager) -> None:
    """The cart holds exactly the chosen products, also after shopping on or loading the page again.

    Flow: add two products, remove one in the cart, go back to the shop, reload, open the cart.
    """
    # Two different prices, so that a mix-up between them would show.
    first, second = sauce.ui.inventory.products()[:2]
    Verify.value(first.price, Check.PRODUCT_PRICES).differs_from(second.price)
    sauce.ui.inventory.add(first)
    sauce.ui.inventory.add(second)
    sauce.ui.inventory.open_cart()
    verify_cart_holds(sauce, first, second)

    sauce.ui.cart.remove(first)
    verify_cart_holds(sauce, second)

    sauce.ui.cart.continue_shopping.click()
    Verify.page(sauce.ui.page).is_at(sauce.ui.inventory.path)
    Verify.element(sauce.ui.inventory.cart_number, Check.CART_NUMBER).has_texts(["1"])

    # Opening the address loads the page anew, as reloading does.
    sauce.ui.inventory.open()
    Verify.element(sauce.ui.inventory.cart_number, Check.CART_NUMBER).has_texts(["1"])
    sauce.ui.inventory.open_cart()
    verify_cart_holds(sauce, second)
