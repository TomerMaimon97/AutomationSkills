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
from src.backend.pages.toolshop.cart_page import CartPage
from src.backend.types.toolshop.cart_page import CartEntry
from src.backend.types.toolshop.invoices_page import Invoice
from src.backend.types.toolshop.postcode_lookup_page import FoundAddress
from src.pages.toolshop.checkout_page import CheckoutPage
from src.pages.toolshop.invoices_page import InvoicesPage
from src.pages.toolshop.login_page import LoginPage
from src.pages.toolshop.product_page import ProductPage
from tests.fixtures.cart_builder import CartBuilder
from utilities.integrations.playwright_utils.playwright_network import BrowserNetwork
from utilities.verifications.verify import Verify


@pytest.mark.smoke
@pytest.mark.private_only
@pytest.mark.requires_feature("carts", "products", "guest_checkout", "postcode_lookup")
@pytest.mark.testcase("TC-0126")
@pytest.mark.requirement("CHECKOUT-04", "CHECKOUT-15", "CHECKOUT-16")
def test_guest_can_buy_a_product(
    cart_builder: CartBuilder,
    cart_page: CartPage,
    product_page: ProductPage,
    checkout_page: CheckoutPage,
    network: BrowserNetwork,
) -> None:
    (product,) = cart_builder.products(ProductKind.ORDINARY)
    product_page.open_product(product.id)
    product_page.buy(2)
    Verify.element(product_page.header.cart_badge, Check.CART_BADGE).has_texts(["2"])
    cart_id = checkout_page.page.stored_for_tab(StorageKey.CART) or ""

    product_page.header.cart_link.click()
    line = checkout_page.cart.line()
    Verify.element(checkout_page.cart.rows, Check.CART_LINES).has_count(1)
    Verify.element(line.title, Check.PRODUCT_NAME).contains_text(product.name)
    Verify.element(line.quantity, Check.PRODUCT_QUANTITY).has_value("2")
    # The lookup is not mocked here, so the page fills in a city that orders accept.
    checkout_page.go_to_payment(GuestFactory().build(), MOCKED_ADDRESS)
    checkout_page.payment.approve(CASH_ON_DELIVERY)
    # The page deletes the cart after the order. Reading it before that would prove nothing.
    with (
        network.expect_response(UrlPattern.CART.format(cart_id=cart_id)),
        network.expect_response(UrlPattern.ORDERS) as answer,
    ):
        checkout_page.payment.place_order()

    # The answer does not list the products, so the cart step and the total stand for them.
    invoice = Verify.response(answer.value).is_successful().fits(Invoice)
    Verify.value(invoice.total, Check.ORDER_TOTAL).is_near(product.price * 2, HALF_A_CENT)
    Verify.element(checkout_page.payment.confirmation, Check.ORDER_CONFIRMATION).contains_text(
        invoice.invoice_number
    )
    Verify.element(checkout_page.header.cart_badge, Check.CART_BADGE).has_count(0)
    Verify.response(cart_page.read(cart_id)).has_status(404)


@pytest.mark.private_only
@pytest.mark.requires_feature("carts", "products", "users", "invoices", "postcode_lookup")
@pytest.mark.testcase("TC-0127")
@pytest.mark.requirement("CHECKOUT-06", "CHECKOUT-11", "CHECKOUT-16")
def test_signed_in_purchase_appears_in_the_account(
    cart_builder: CartBuilder,
    checkout_page: CheckoutPage,
    login_page: LoginPage,
    network: BrowserNetwork,
    account: Account,
) -> None:
    (product,) = cart_builder.products(ProductKind.ORDINARY)
    cart = cart_builder.fill_with(CartEntry(product=product, quantity=STARTING_QUANTITY))
    checkout_page.open_with(cart.id)
    total = checkout_page.cart.total.text
    checkout_page.cart.proceed.click()
    login_page.sign_in(account)
    checkout_page.sign_in.proceed.click()
    # The saved address arrives late, and orders refuse its city. Wait for it, then for the lookup.
    fields = checkout_page.address.fields
    Verify.element(fields[AddressField.CITY], Check.CITY).has_value(account.address.city)
    with network.expect_response(UrlPattern.POSTCODE_LOOKUP) as lookup:
        checkout_page.address.look_up(MOCKED_ADDRESS)
    found = Verify.response(lookup.value).has_status(200).fits(FoundAddress)
    Verify.element(fields[AddressField.CITY], Check.CITY).has_value(found.city)
    checkout_page.address.proceed.click()
    checkout_page.payment.approve(BANK_TRANSFER)
    with network.expect_response(UrlPattern.ORDERS) as answer:
        checkout_page.payment.place_order()

    invoice = Verify.response(answer.value).is_successful().fits(Invoice)
    Verify.element(checkout_page.payment.confirmation, Check.ORDER_CONFIRMATION).contains_text(
        invoice.invoice_number
    )
    invoices_page = InvoicesPage(checkout_page.page)
    invoices_page.open()

    rows = Verify.element(invoices_page.rows, Check.INVOICE_ROWS).has_count(1)
    rows.contains_text(invoice.invoice_number).contains_text(total)
