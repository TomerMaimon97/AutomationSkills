"""UI tests of the Toolshop page of one invoice."""

import pytest

from resources.messages import Check
from resources.names import Defect
from resources.test_data.toolshop.cart_page import ORDINARY_ONLY
from resources.test_data.toolshop.payment_page import OTHER_CVV_CARD
from resources.types.toolshop.invoices_page import Order
from resources.types.toolshop.users_page import Address
from src.backend.pages.toolshop.invoices_page import InvoicesPage as InvoicesApiPage
from src.backend.types.toolshop.invoices_page import Invoice
from src.backend.types.toolshop.users_page import AccessToken
from src.pages.toolshop.invoice_page import InvoicePage
from src.pages.toolshop.login_page import LoginPage
from tests.fixtures.cart_builder import CartBuilder
from utilities.known_defect import KnownDefect
from utilities.verifications.verify import Verify


@pytest.fixture
def card_invoice(
    cart_builder: CartBuilder,
    invoices_api_page: InvoicesApiPage,
    billing_address: Address,
    session: AccessToken,
) -> Invoice:
    """Order something by card as the test's new customer. An order cannot be deleted."""
    cart = cart_builder.fill(ORDINARY_ONLY)
    order = Order(cart_id=cart.id, address=billing_address, payment=OTHER_CVV_CARD)
    placed = invoices_api_page.place_order(order, session.access_token)
    return Verify.response(placed).is_successful().fits(Invoice)


@pytest.mark.security
@pytest.mark.private_only
@pytest.mark.requires_feature("carts", "products", "users", "invoices", "postcode_lookup")
@pytest.mark.testcase("TC-0128")
@pytest.mark.requirement("CHECKOUT-20")
def test_invoice_hides_the_card_details(
    login_page: LoginPage, invoice_page: InvoicePage, session: AccessToken, card_invoice: Invoice
) -> None:
    login_page.open()
    login_page.use_session(session.access_token)

    invoice_page.open_invoice(card_invoice.id)

    Verify.element(invoice_page.number, Check.INVOICE_NUMBER).has_value(card_invoice.invoice_number)
    Verify.element(invoice_page.payment_method, Check.PAYMENT_METHOD).is_visible()
    # Only whether they are shown leaves the page object, because reports are public.
    shown = invoice_page.shows_card(OTHER_CVV_CARD)
    with KnownDefect(Defect.CHECKOUT_CARD_SHOWN):
        Verify.value(shown, Check.CARD_DETAILS_SHOWN).equals((False, False))
