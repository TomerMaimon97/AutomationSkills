"""UI tests of the SauceDemo cart."""

import pytest

from resources.messages import Check
from resources.types.saucedemo.inventory_page import Product
from src.pages.saucedemo_pages import SauceDemoPages
from utilities.verifications.verify import Verify


def verify_cart_holds(sauce: SauceDemoPages, *products: Product) -> None:
    """Verify that the cart holds exactly these products, one of each."""
    cart = sauce.cart
    Verify.page(sauce.page).is_at(cart.path)
    names = [product.name for product in products]
    prices = [product.price_text for product in products]
    Verify.element(cart.product_names, Check.PRODUCT_NAMES).has_texts(names)
    Verify.element(cart.product_prices, Check.PRODUCT_PRICES).has_texts(prices)
    Verify.element(cart.quantities, Check.QUANTITIES).has_texts(["1"] * len(products))
    Verify.element(cart.cart_number, Check.CART_NUMBER).has_texts([str(len(products))])


@pytest.mark.prod_safe
@pytest.mark.requires_feature("products", "cart")
@pytest.mark.testcase("TC-0272")
@pytest.mark.requirement("CART-01", "CART-02", "CART-03", "CART-04")
@pytest.mark.usefixtures("sauce_signed_in")
def test_cart_keeps_exactly_the_chosen_products(sauce: SauceDemoPages) -> None:
    first, second = sauce.inventory.products()[:2]
    Verify.value(first.price, Check.PRODUCT_PRICES).differs_from(second.price)
    sauce.inventory.add(first)
    sauce.inventory.add(second)
    sauce.inventory.open_cart()
    verify_cart_holds(sauce, first, second)

    sauce.cart.remove(first)
    verify_cart_holds(sauce, second)

    sauce.cart.continue_shopping.click()
    Verify.page(sauce.page).is_at(sauce.inventory.path)
    Verify.element(sauce.inventory.cart_number, Check.CART_NUMBER).has_texts(["1"])

    # Opening the address loads the page anew, as reloading does.
    sauce.inventory.open()
    Verify.element(sauce.inventory.cart_number, Check.CART_NUMBER).has_texts(["1"])
    sauce.inventory.open_cart()
    verify_cart_holds(sauce, second)
