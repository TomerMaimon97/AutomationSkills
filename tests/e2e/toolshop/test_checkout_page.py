"""End-to-end tests of buying something in the Toolshop. They place real orders."""

import pytest

from resources.messages import Check
from resources.names import StorageKey, UrlPattern
from resources.test_data.toolshop.checkout_page import MOCKED_ADDRESS, STARTING_QUANTITY
from resources.test_data.toolshop.invoices_page import HALF_A_CENT, GuestFactory
from resources.test_data.toolshop.payment_page import BANK_TRANSFER, CASH_ON_DELIVERY
from resources.types.toolshop.checkout_page import AddressField
from resources.types.toolshop.products_page import ProductKind
from resources.types.toolshop.users_page import Account
from src.backend.types.toolshop.cart_page import CartEntry
from src.backend.types.toolshop.invoices_page import Invoice
from src.backend.types.toolshop.postcode_lookup_page import FoundAddress
from tests.fixtures.toolshop_manager import ToolshopManager
from utilities.verifications.verify import Verify


@pytest.mark.smoke
@pytest.mark.private_only
@pytest.mark.testcase("TC-0126")
def test_guest_can_buy_a_product(toolshop: ToolshopManager) -> None:
    checkout = toolshop.checkout
    (product,) = toolshop.carts.products(ProductKind.ORDINARY)
    toolshop.ui.product.open_product(product.id)
    toolshop.ui.product.buy(2)
    Verify.element(toolshop.ui.product.header.cart_badge, Check.CART_BADGE).has_texts(["2"])
    cart_id = checkout.page.stored_for_tab(StorageKey.CART) or ""

    toolshop.ui.product.header.cart_link.click()
    line = checkout.cart.line()
    Verify.element(checkout.cart.rows, Check.CART_LINES).has_count(1)
    Verify.element(line.title, Check.PRODUCT_NAME).contains_text(product.name)
    Verify.element(line.quantity, Check.PRODUCT_QUANTITY).has_value("2")
    # The lookup is not mocked here, so the page fills in a city that orders accept.
    checkout.go_to_payment(GuestFactory().build(), MOCKED_ADDRESS)
    checkout.payment.approve(CASH_ON_DELIVERY)
    # The page deletes the cart after the order. Reading it before that would prove nothing.
    with (
        toolshop.network.expect_response(UrlPattern.CART.format(cart_id=cart_id)),
        toolshop.network.expect_response(UrlPattern.ORDERS) as answer,
    ):
        checkout.payment.place_order()

    # The answer does not list the products, so the cart step and the total stand for them.
    invoice = Verify.response(answer.value).is_successful().fits(Invoice)
    Verify.value(invoice.total, Check.ORDER_TOTAL).is_near(product.price * 2, HALF_A_CENT)
    Verify.element(checkout.payment.confirmation, Check.ORDER_CONFIRMATION).contains_text(
        invoice.invoice_number
    )
    Verify.element(checkout.header.cart_badge, Check.CART_BADGE).has_count(0)
    Verify.response(toolshop.api.cart.read(cart_id)).has_status(404)


@pytest.mark.private_only
@pytest.mark.testcase("TC-0127")
def test_signed_in_purchase_appears_in_the_account(
    toolshop: ToolshopManager, account: Account
) -> None:
    checkout = toolshop.checkout
    (product,) = toolshop.carts.products(ProductKind.ORDINARY)
    cart = toolshop.carts.fill_with(CartEntry(product=product, quantity=STARTING_QUANTITY))
    checkout.open_with(cart.id)
    total = checkout.cart.total.text
    checkout.cart.proceed.click()
    toolshop.ui.login.sign_in(account)
    checkout.sign_in.proceed.click()
    # The saved address arrives late, and orders refuse its city. Wait for it, then for the lookup.
    fields = checkout.address.fields
    Verify.element(fields[AddressField.CITY], Check.CITY).has_value(account.address.city)
    with toolshop.network.expect_response(UrlPattern.POSTCODE_LOOKUP) as lookup:
        checkout.address.look_up(MOCKED_ADDRESS)
    found = Verify.response(lookup.value).has_status(200).fits(FoundAddress)
    Verify.element(fields[AddressField.CITY], Check.CITY).has_value(found.city)
    checkout.address.proceed.click()
    checkout.payment.approve(BANK_TRANSFER)
    with toolshop.network.expect_response(UrlPattern.ORDERS) as answer:
        checkout.payment.place_order()

    invoice = Verify.response(answer.value).is_successful().fits(Invoice)
    Verify.element(checkout.payment.confirmation, Check.ORDER_CONFIRMATION).contains_text(
        invoice.invoice_number
    )
    toolshop.ui.invoices.open()

    rows = Verify.element(toolshop.ui.invoices.rows, Check.INVOICE_ROWS).has_count(1)
    rows.contains_text(invoice.invoice_number).contains_text(total)
