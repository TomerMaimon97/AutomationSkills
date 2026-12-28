"""UI tests of the overview of a SauceDemo order."""

import pytest

from resources.messages import Check
from resources.test_data.saucedemo.checkout_complete_page import THANK_YOU
from resources.test_data.saucedemo.checkout_details_page import CUSTOMER
from src.frontend.pages.saucedemo.cart_page import CartPage
from src.frontend.pages.saucedemo.checkout_complete_page import CheckoutCompletePage
from src.frontend.pages.saucedemo.checkout_details_page import CheckoutDetailsPage
from src.frontend.pages.saucedemo.checkout_overview_page import CheckoutOverviewPage
from src.frontend.pages.saucedemo.inventory_page import InventoryPage
from utilities.verifications.verify import Verify


@pytest.mark.smoke
@pytest.mark.prod_safe
@pytest.mark.requires_feature("products", "cart", "checkout")
@pytest.mark.testcase("TC-0273")
@pytest.mark.requirement("CHECKOUT-02", "CHECKOUT-03", "CHECKOUT-04")
def test_order_adds_up_and_empties_the_cart(
    sauce_inventory_page: InventoryPage,
    sauce_cart_page: CartPage,
    sauce_checkout_details_page: CheckoutDetailsPage,
    sauce_checkout_overview_page: CheckoutOverviewPage,
    sauce_checkout_complete_page: CheckoutCompletePage,
) -> None:
    products = sauce_inventory_page.products()[:2]
    for product in products:
        sauce_inventory_page.add(product)
    sauce_inventory_page.open_cart()
    sauce_cart_page.checkout.click()
    sauce_checkout_details_page.enter(CUSTOMER)

    overview = sauce_checkout_overview_page
    names = [product.name for product in products]
    Verify.page(overview.page).is_at(CheckoutOverviewPage.path)
    Verify.element(overview.product_names, Check.PRODUCT_NAMES).has_texts(names)
    prices = sum(product.price for product in products)
    Verify.value(overview.item_total, Check.ITEM_TOTAL).equals(prices)
    Verify.value(overview.total, Check.ORDER_TOTAL).equals(overview.item_total + overview.tax)

    overview.finish()

    complete = sauce_checkout_complete_page
    Verify.element(complete.thank_you, Check.THANK_YOU).has_texts([THANK_YOU])
    Verify.element(complete.cart_number, Check.CART_NUMBER).has_count(0)
    complete.open_cart()
    Verify.element(sauce_cart_page.checkout, Check.CHECKOUT_BUTTON).is_visible()
    Verify.element(sauce_cart_page.product_names, Check.PRODUCT_NAMES).has_count(0)
