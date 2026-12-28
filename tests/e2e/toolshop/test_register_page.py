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
from src.pages.toolshop.account_page import AccountPage
from src.pages.toolshop.checkout_page import CheckoutPage
from src.pages.toolshop.home_page import HomePage
from src.pages.toolshop.invoices_page import InvoicesPage
from src.pages.toolshop.login_page import LoginPage
from src.pages.toolshop.product_page import ProductPage
from src.pages.toolshop.register_page import RegisterPage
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
    register_page: RegisterPage,
    checkout_page: CheckoutPage,
    network: BrowserNetwork,
) -> None:
    tab, header = checkout_page.page, checkout_page.header
    register_page.open()
    register_page.fill_in(new_account, HOUSE_NUMBER)
    Verify.element(register_page.street, Check.STREET).has_value(new_account.address.street)
    register_page.submit()
    Verify.page(tab).is_at(LoginPage.path)
    LoginPage(tab).sign_in(new_account)
    Verify.page(tab).is_at(AccountPage.path)
    Verify.element(header.account_menu, Check.ACCOUNT_MENU).contains_text(new_account.full_name)

    (product,) = cart_builder.products(ProductKind.ORDINARY)
    home_page = HomePage(tab)
    home_page.open()
    home_page.search(product.name)
    Verify.element(home_page.search_results, Check.SEARCH_RESULTS).is_visible()
    home_page.choose_product(product.id)
    ProductPage(tab).buy(2)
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
    rows = Verify.element(InvoicesPage(tab).rows, Check.INVOICE_ROWS).has_count(1)
    rows.contains_text(invoice.invoice_number).contains_text(total)
