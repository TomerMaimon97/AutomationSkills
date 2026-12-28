"""UI tests of the SauceDemo cart."""

import pytest

from resources.messages import Check
from resources.types.saucedemo.inventory_page import Product
from src.frontend.pages.saucedemo.cart_page import CartPage
from src.frontend.pages.saucedemo.inventory_page import InventoryPage
from utilities.verifications.verify import Verify


def verify_cart_holds(cart: CartPage, *products: Product) -> None:
    """Verify that the cart holds exactly these products, one of each."""
    Verify.page(cart.page).is_at(CartPage.path)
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
def test_cart_keeps_exactly_the_chosen_products(
    sauce_inventory_page: InventoryPage, sauce_cart_page: CartPage
) -> None:
    first, second = sauce_inventory_page.products()[:2]
    Verify.value(first.price, Check.PRODUCT_PRICES).differs_from(second.price)
    sauce_inventory_page.add(first)
    sauce_inventory_page.add(second)
    sauce_inventory_page.open_cart()
    verify_cart_holds(sauce_cart_page, first, second)

    sauce_cart_page.remove(first)
    verify_cart_holds(sauce_cart_page, second)

    sauce_cart_page.continue_shopping.click()
    Verify.page(sauce_inventory_page.page).is_at(InventoryPage.path)
    Verify.element(sauce_inventory_page.cart_number, Check.CART_NUMBER).has_texts(["1"])

    # Opening the address loads the page anew, as reloading does.
    sauce_inventory_page.open()
    Verify.element(sauce_inventory_page.cart_number, Check.CART_NUMBER).has_texts(["1"])
    sauce_inventory_page.open_cart()
    verify_cart_holds(sauce_cart_page, second)
