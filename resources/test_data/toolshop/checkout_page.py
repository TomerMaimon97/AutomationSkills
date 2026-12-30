"""Test data for the checkout page."""

import re
from decimal import Decimal
from pathlib import Path

from resources.names import ApiPath
from resources.test_data.toolshop.invoices_page import COUNTRY, POSTCODE
from resources.test_data.toolshop.payment_page import (
    BANK_TRANSFER,
    CREDIT_CARD,
    GIFT_CARD,
    INSTALMENTS,
)
from resources.types.toolshop.checkout_page import BillingAddress, QuantityCase, RefusedOrder
from utilities.integrations.pandas_utils.pandas_table import PandasTable
from utilities.types.accessibility import Violation
from utilities.types.json import Json
from utilities.types.request import AllowedChange

# The only changes that the page may send in tests which may run on the live shop. They concern
# the test's own cart, whose ID nobody else has, and a check that charges nobody.
_ID = "[0-9a-z]+"
ALLOWED_CHANGES = (
    AllowedChange(method="PUT", path=f"/carts/{_ID}/product/quantity"),
    AllowedChange(method="DELETE", path=f"/carts/{_ID}/product/{_ID}"),
    AllowedChange(method="DELETE", path=f"/carts/{_ID}"),
    AllowedChange(method="POST", path=ApiPath.PAYMENT_CHECK),
)

EMPTY_CART = "The cart is empty. Nothing to display."
TOO_MANY = "You can order at most 99 of this product."
# Shown amounts are rounded, so they may be exactly half a cent away, but no more.
SHOWN_AMOUNT = Decimal("0.005001")

EMAIL_MISSING = "Email is required"
EMAIL_INVALID = "Email format is invalid"
FIRST_NAME_MISSING = "First name is required"
LAST_NAME_MISSING = "Last name is required"
MALFORMED_EMAIL = "guest.example.com"

# TC-0114
STARTING_QUANTITY = 5
QUANTITY_CASES = PandasTable(
    Path(__file__).with_name("checkout_page_quantities.csv"), QuantityCase
).rows()

# The house number occurs in no other field, so an order that holds it got it from there.
MOCKED_ADDRESS = BillingAddress(
    country=COUNTRY,
    postcode=POSTCODE,
    house_number="4711",
    street="Mocked Street",
    city="Mocktown",
    state="Mockland",
)
# With this answer the page leaves the street, city and state to the shopper.
NO_ADDRESS_FOUND: Json = {"message": "No address found"}
# How the names of the address fields in an order start.
ORDER_ADDRESS_PREFIX = "billing_"

PAYMENT_ACCEPTED: Json = {"message": "Payment was successful"}
MOCKED_INVOICE_NUMBER = "INV-MOCKED"
MOCKED_ORDER: Json = {"id": "mocked", "invoice_number": MOCKED_INVOICE_NUMBER}
ORDER_ERROR: Json = {"message": "Mocked refusal"}

# TC-0122: every way to pay that asks for details.
PAYMENTS_WITH_DETAILS = (BANK_TRANSFER, CREDIT_CARD, GIFT_CARD, INSTALMENTS)

# TC-0123: requests that Confirm may send, as ``BrowserNetwork.record_changes`` lists them.
PAYMENT_CHECK_REQUEST = f"POST {ApiPath.PAYMENT_CHECK}"
PAYMENT_OR_ORDER_REQUESTS = (PAYMENT_CHECK_REQUEST, f"POST {ApiPath.INVOICES}")
# Another text than the first approval has, which stays on the page.
NEW_APPROVAL = "The new payment was approved"
NEWLY_ACCEPTED: Json = {"message": NEW_APPROVAL}
APPROVED_OR_ORDERED = re.compile(f"{NEW_APPROVAL}|{MOCKED_INVOICE_NUMBER}")

# TC-0124
REFUSED_ORDERS = PandasTable(
    Path(__file__).with_name("checkout_page_refused_orders.csv"), RefusedOrder
).rows()

# Reviewed defects of the shop. Each one needs its ID here and in the requirements.
KNOWN_VIOLATIONS = frozenset(
    {
        # HOME-DEFECT-04
        Violation(rule="label-content-name-mismatch", element="#language"),
        # CHECKOUT-DEFECT-11
        Violation(rule="aria-required-children", element=".nav"),
        Violation(rule="aria-required-parent", element='a[href$="#signin-tab"]'),
        Violation(rule="aria-required-parent", element='a[href$="#guest-tab"]'),
        Violation(rule="listitem", element=".nav > .nav-item:nth-child(1)"),
        Violation(rule="listitem", element=".nav > .nav-item:nth-child(2)"),
        # CHECKOUT-DEFECT-12
        Violation(rule="label-content-name-mismatch", element='a[data-test="nav-cart"]'),
    }
)
