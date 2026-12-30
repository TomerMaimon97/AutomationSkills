"""Penetration tests against Toolshop orders and invoices.

Both place or reach real orders, so they are intrusive and run only on the private copy.
"""

import pytest

from resources.messages import Check
from resources.test_data.toolshop.invoices_page import TAMPERED_ORDER_EXTRA, TINY_TOTAL
from resources.types.toolshop.invoices_page import Order
from src.backend.types.toolshop.invoices_page import Invoice
from src.backend.types.toolshop.users_page import SignedInCustomer
from tests.fixtures.toolshop_manager import ToolshopManager
from utilities.verifications.verify import Verify


@pytest.mark.security
@pytest.mark.intrusive
@pytest.mark.testcase("TC-0583")
def test_a_client_sent_order_total_is_ignored(
    toolshop: ToolshopManager, order: Order, customer: SignedInCustomer
) -> None:
    """The server computes the invoice total itself and ignores a tiny total sent with the order."""
    placed = toolshop.api.invoices.place_raw(
        {**order.as_json(), **TAMPERED_ORDER_EXTRA}, customer.token
    )

    invoice = Verify.response(placed).is_successful().fits(Invoice)
    Verify.value(invoice.total, Check.TAMPERED_TOTAL).differs_from(TINY_TOTAL)
    computed = invoice.subtotal - invoice.additional_discount_amount - invoice.eco_discount_amount
    Verify.value(invoice.total, Check.TAMPERED_TOTAL).equals(computed)


@pytest.mark.security
@pytest.mark.intrusive
@pytest.mark.testcase("TC-0584")
def test_a_customer_cannot_read_another_customers_invoice(
    toolshop: ToolshopManager, invoice: Invoice, other_customer: SignedInCustomer
) -> None:
    """A second customer cannot read or download the first customer's invoice by its id.

    Flow: with the second customer's token, read the first customer's invoice and its PDF.
    """
    read = toolshop.api.invoices.read(invoice.id, other_customer.token)
    pdf = toolshop.api.invoices.download_pdf(invoice.id, other_customer.token)

    Verify.response(read).is_refused()
    Verify.response(pdf).is_refused()
    Verify.items(read.text()).excludes(invoice.invoice_number)
