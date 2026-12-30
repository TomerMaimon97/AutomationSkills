"""UI tests of the SauceDemo product list."""

import pytest

from resources.messages import Check
from resources.types.saucedemo.inventory_page import SortOrder
from tests.fixtures.saucedemo_manager import SauceDemoManager
from utilities.verifications.verify import Verify


@pytest.mark.prod_safe
@pytest.mark.testcase("TC-0270")
@pytest.mark.usefixtures("sauce_signed_in")
def test_products_can_be_sorted(sauce: SauceDemoManager) -> None:
    """The list can be sorted by name and by price in both directions, and never loses a product.

    Flow: work out each order from the list itself, choose every option once, and compare.
    """
    shop = sauce.ui.inventory
    products = shop.products()
    names = sorted(product.name for product in products)
    by_price = sorted((product.price, product.price_text) for product in products)
    prices = [price_text for _, price_text in by_price]
    Verify.value(len(set(prices)) > 1, Check.DIFFERENT_PRICES).equals(expected=True)
    Verify.element(shop.product_names, Check.PRODUCT_NAMES).has_texts(names)

    # Only the prices are compared, because no rule orders products that cost the same.
    shop.sort_by(SortOrder.PRICE_LOW_TO_HIGH)
    Verify.element(shop.product_prices, Check.PRODUCT_PRICES).has_texts(prices)
    Verify.value(set(shop.products()), Check.PRODUCTS).equals(set(products))

    shop.sort_by(SortOrder.PRICE_HIGH_TO_LOW)
    Verify.element(shop.product_prices, Check.PRODUCT_PRICES).has_texts(prices[::-1])
    Verify.value(set(shop.products()), Check.PRODUCTS).equals(set(products))

    shop.sort_by(SortOrder.NAME_Z_TO_A)
    Verify.element(shop.product_names, Check.PRODUCT_NAMES).has_texts(names[::-1])
    Verify.value(set(shop.products()), Check.PRODUCTS).equals(set(products))

    # Last, because the list already opens this way.
    shop.sort_by(SortOrder.NAME_A_TO_Z)
    Verify.element(shop.product_names, Check.PRODUCT_NAMES).has_texts(names)
    Verify.value(set(shop.products()), Check.PRODUCTS).equals(set(products))


@pytest.mark.prod_safe
@pytest.mark.testcase("TC-0271")
@pytest.mark.usefixtures("sauce_signed_in")
def test_cart_number_follows_added_and_removed_products(sauce: SauceDemoManager) -> None:
    """The number on the cart and the button of each product follow what is in the cart.

    Flow: add two products, remove the first, and check the number and buttons after each step.
    """
    shop = sauce.ui.inventory
    first, second = shop.products()[:2]
    Verify.element(shop.cart_number, Check.CART_NUMBER).has_count(0)

    for number, product in enumerate((first, second), start=1):
        shop.add(product)
        Verify.element(shop.cart_number, Check.CART_NUMBER).has_texts([str(number)])
        Verify.element(shop.remove_button(product), Check.REMOVE_BUTTON).is_visible()
        Verify.element(shop.add_button(product), Check.ADD_BUTTON).has_count(0)

    shop.remove(first)
    Verify.element(shop.cart_number, Check.CART_NUMBER).has_texts(["1"])
    Verify.element(shop.add_button(first), Check.ADD_BUTTON).is_visible()
    Verify.element(shop.remove_button(first), Check.REMOVE_BUTTON).has_count(0)
    Verify.element(shop.remove_button(second), Check.REMOVE_BUTTON).is_visible()
