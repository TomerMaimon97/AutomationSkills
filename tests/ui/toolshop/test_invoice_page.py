"""UI tests of the Toolshop page of one invoice."""

import pytest

from resources.messages import Check
from resources.names import Defect
from resources.test_data.toolshop.cart_page import ORDINARY_ONLY
from resources.test_data.toolshop.payment_page import OTHER_CVV_CARD
from resources.types.toolshop.invoices_page import Order
from resources.types.toolshop.users_page import Address
from src.backend.types.toolshop.invoices_page import Invoice
from src.backend.types.toolshop.users_page import AccessToken
from tests.fixtures.toolshop_manager import ToolshopManager
from utilities.known_defect import KnownDefect
from utilities.verifications.verify import Verify


@pytest.fixture
def card_invoice(
    toolshop: ToolshopManager, billing_address: Address, session: AccessToken
) -> Invoice:
    """Order something by card as the test's new customer. An order cannot be deleted."""
    cart = toolshop.carts.fill(ORDINARY_ONLY)
    order = Order(cart_id=cart.id, address=billing_address, payment=OTHER_CVV_CARD)
    placed = toolshop.api.invoices.place_order(order, session.access_token)
    return Verify.response(placed).is_successful().fits(Invoice)


@pytest.mark.security
@pytest.mark.private_only
@pytest.mark.testcase("TC-0128")
def test_invoice_hides_the_card_details(
    toolshop: ToolshopManager, session: AccessToken, card_invoice: Invoice
) -> None:
    """An invoice does not show the card details that paid for it.

    Flow: order by card through the API, open the invoice as that customer, look for the details.
    """
    # Use the session of the customer who placed the order.
    toolshop.ui.login.open()
    toolshop.ui.login.use_session(session.access_token)

    toolshop.ui.invoice.open_invoice(card_invoice.id)

    Verify.element(toolshop.ui.invoice.number, Check.INVOICE_NUMBER).has_value(
        card_invoice.invoice_number
    )
    Verify.element(toolshop.ui.invoice.payment_method, Check.PAYMENT_METHOD).is_visible()
    # Only whether they are shown leaves the page object, because reports are public.
    shown = toolshop.ui.invoice.shows_card(OTHER_CVV_CARD)
    # Known bug: the invoice shows the full card number and the security code.
    with KnownDefect(Defect.CHECKOUT_CARD_SHOWN):
        Verify.value(shown, Check.CARD_DETAILS_SHOWN).equals((False, False))
