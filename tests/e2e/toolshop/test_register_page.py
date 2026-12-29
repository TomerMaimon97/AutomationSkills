"""End-to-end test of a new Toolshop customer. It places a real order."""

import pytest

from resources.messages import Check
from resources.names import UrlPattern
from resources.test_data.toolshop.invoices_page import HALF_A_CENT, HOUSE_NUMBER
from resources.test_data.toolshop.payment_page import GIFT_CARD
from resources.types.toolshop.checkout_page import AddressField
from resources.types.toolshop.products_page import ProductKind
from resources.types.toolshop.users_page import Account
from src.backend.types.toolshop.invoices_page import Invoice
from tests.fixtures.toolshop_manager import ToolshopManager
from utilities.verifications.verify import Verify


@pytest.mark.private_only
@pytest.mark.testcase("TC-0332")
def test_new_customer_can_register_and_buy_a_product(
    toolshop: ToolshopManager, new_account: Account
) -> None:
    """A new customer can register, buy a product and find the invoice in their account.

    Flow: register, sign in, search, add two to the cart, pay by gift card, open the invoices.
    """
    checkout = toolshop.checkout
    header = checkout.header
    toolshop.ui.register.open()
    toolshop.ui.register.fill_in(new_account, HOUSE_NUMBER)
    Verify.element(toolshop.ui.register.street, Check.STREET).has_value(new_account.address.street)
    toolshop.ui.register.submit()
    Verify.page(toolshop.ui.page).is_at(toolshop.ui.login.path)
    toolshop.ui.login.sign_in(new_account)
    Verify.page(toolshop.ui.page).is_at(toolshop.ui.account.path)
    Verify.element(header.account_menu, Check.ACCOUNT_MENU).contains_text(new_account.full_name)

    # Find the product through the search, as a customer does.
    (product,) = toolshop.carts.products(ProductKind.ORDINARY)
    toolshop.ui.home.open()
    toolshop.ui.home.search(product.name)
    Verify.element(toolshop.ui.home.search_results, Check.SEARCH_RESULTS).is_visible()
    toolshop.ui.home.choose_product(product.id)
    toolshop.ui.product.buy(2)
    header.cart_link.click()
    Verify.element(checkout.cart.rows, Check.CART_LINES).has_count(1)
    total = checkout.cart.total.text
    checkout.cart.proceed.click()
    # The saved address arrives late, and would replace a house number typed before it.
    # The page asks for it a second time if the address step opens before it is there.
    city = checkout.address.fields[AddressField.CITY]
    Verify.element(city, Check.CITY).has_value(new_account.address.city)
    checkout.sign_in.proceed.click()
    checkout.address.enter({AddressField.HOUSE_NUMBER: HOUSE_NUMBER})
    checkout.address.proceed.click()
    checkout.payment.approve(GIFT_CARD)
    with toolshop.network.expect_response(UrlPattern.ORDERS) as answer:
        checkout.payment.place_order()

    # The order is confirmed, and the account lists it with the total that the cart showed.
    invoice = Verify.response(answer.value).is_successful().fits(Invoice)
    Verify.value(invoice.total, Check.ORDER_TOTAL).is_near(product.price * 2, HALF_A_CENT)
    Verify.element(checkout.payment.confirmation, Check.ORDER_CONFIRMATION).contains_text(
        invoice.invoice_number
    )
    Verify.element(header.cart_badge, Check.CART_BADGE).has_count(0)
    header.open_invoices()
    rows = Verify.element(toolshop.ui.invoices.rows, Check.INVOICE_ROWS).has_count(1)
    rows.contains_text(invoice.invoice_number).contains_text(total)
