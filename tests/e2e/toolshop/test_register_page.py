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
from src.pages.toolshop.checkout_page import CheckoutPage
from src.pages.toolshop_pages import ToolshopPages
from tests.fixtures.cart_builder import CartBuilder
from utilities.integrations.playwright_utils.playwright_network import BrowserNetwork
from utilities.verifications.verify import Verify


@pytest.mark.private_only
@pytest.mark.requires_feature("carts", "products", "users", "invoices", "postcode_lookup")
@pytest.mark.testcase("TC-0332")
@pytest.mark.requirement("REGISTER-01", "CHECKOUT-13", "CHECKOUT-16")
def test_new_customer_can_register_and_buy_a_product(
    cart_builder: CartBuilder,
    new_account: Account,
    toolshop: ToolshopPages,
    checkout_page: CheckoutPage,
    network: BrowserNetwork,
) -> None:
    header = checkout_page.header
    toolshop.register.open()
    toolshop.register.fill_in(new_account, HOUSE_NUMBER)
    Verify.element(toolshop.register.street, Check.STREET).has_value(new_account.address.street)
    toolshop.register.submit()
    Verify.page(toolshop.page).is_at(toolshop.login.path)
    toolshop.login.sign_in(new_account)
    Verify.page(toolshop.page).is_at(toolshop.account.path)
    Verify.element(header.account_menu, Check.ACCOUNT_MENU).contains_text(new_account.full_name)

    (product,) = cart_builder.products(ProductKind.ORDINARY)
    toolshop.home.open()
    toolshop.home.search(product.name)
    Verify.element(toolshop.home.search_results, Check.SEARCH_RESULTS).is_visible()
    toolshop.home.choose_product(product.id)
    toolshop.product.buy(2)
    header.cart_link.click()
    Verify.element(checkout_page.cart.rows, Check.CART_LINES).has_count(1)
    total = checkout_page.cart.total.text
    checkout_page.cart.proceed.click()
    # The saved address arrives late, and would replace a house number typed before it.
    # The page asks for it a second time if the address step opens before it is there.
    city = checkout_page.address.fields[AddressField.CITY]
    Verify.element(city, Check.CITY).has_value(new_account.address.city)
    checkout_page.sign_in.proceed.click()
    checkout_page.address.enter({AddressField.HOUSE_NUMBER: HOUSE_NUMBER})
    checkout_page.address.proceed.click()
    checkout_page.payment.approve(GIFT_CARD)
    with network.expect_response(UrlPattern.ORDERS) as answer:
        checkout_page.payment.place_order()

    invoice = Verify.response(answer.value).is_successful().fits(Invoice)
    Verify.value(invoice.total, Check.ORDER_TOTAL).is_near(product.price * 2, HALF_A_CENT)
    Verify.element(checkout_page.payment.confirmation, Check.ORDER_CONFIRMATION).contains_text(
        invoice.invoice_number
    )
    Verify.element(header.cart_badge, Check.CART_BADGE).has_count(0)
    header.open_invoices()
    rows = Verify.element(toolshop.invoices.rows, Check.INVOICE_ROWS).has_count(1)
    rows.contains_text(invoice.invoice_number).contains_text(total)
