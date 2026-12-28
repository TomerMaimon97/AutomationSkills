"""UI tests of the Toolshop page of one invoice."""

import pytest

from resources.messages import Check
from resources.names import Defect
from resources.test_data.toolshop.cart_page import ORDINARY_ONLY
from resources.test_data.toolshop.payment_page import OTHER_CVV_CARD
from resources.types.toolshop.invoices_page import Order
from resources.types.toolshop.users_page import Address
from src.backend.pages.toolshop_api import ToolshopApi
from src.backend.types.toolshop.invoices_page import Invoice
from src.backend.types.toolshop.users_page import AccessToken
from src.pages.toolshop_pages import ToolshopPages
from tests.fixtures.cart_builder import CartBuilder
from utilities.known_defect import KnownDefect
from utilities.verifications.verify import Verify


@pytest.fixture
def card_invoice(
    cart_builder: CartBuilder,
    toolshop_api: ToolshopApi,
    billing_address: Address,
    session: AccessToken,
) -> Invoice:
    """Order something by card as the test's new customer. An order cannot be deleted."""
    cart = cart_builder.fill(ORDINARY_ONLY)
    order = Order(cart_id=cart.id, address=billing_address, payment=OTHER_CVV_CARD)
    placed = toolshop_api.invoices.place_order(order, session.access_token)
    return Verify.response(placed).is_successful().fits(Invoice)


@pytest.mark.security
@pytest.mark.private_only
@pytest.mark.requires_feature("carts", "products", "users", "invoices", "postcode_lookup")
@pytest.mark.testcase("TC-0128")
@pytest.mark.requirement("CHECKOUT-20")
def test_invoice_hides_the_card_details(
    toolshop: ToolshopPages, session: AccessToken, card_invoice: Invoice
) -> None:
    toolshop.login.open()
    toolshop.login.use_session(session.access_token)

    toolshop.invoice.open_invoice(card_invoice.id)

    Verify.element(toolshop.invoice.number, Check.INVOICE_NUMBER).has_value(
        card_invoice.invoice_number
    )
    Verify.element(toolshop.invoice.payment_method, Check.PAYMENT_METHOD).is_visible()
    # Only whether they are shown leaves the page object, because reports are public.
    shown = toolshop.invoice.shows_card(OTHER_CVV_CARD)
    with KnownDefect(Defect.CHECKOUT_CARD_SHOWN):
        Verify.value(shown, Check.CARD_DETAILS_SHOWN).equals((False, False))
