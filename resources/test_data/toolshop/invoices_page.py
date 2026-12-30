"""Test data for the invoices page, and for orders."""

import secrets
from decimal import Decimal

from resources.types.toolshop.invoices_page import Guest
from utilities.types.json import Json

INVOICES_TITLE = "Invoices"
NO_INVOICES: Json = {
    "current_page": 1,
    "last_page": 1,
    "per_page": 15,
    "from": None,
    "to": None,
    "total": 0,
    "data": [],
}

# The API does not round amounts, so each must be less than this from the exact one.
HALF_A_CENT = Decimal("0.005")

# A change of status needs a text of 5 to 50 characters. TC-0192
STATUS_REASON = "Changed by a test"

# The postcode lookup makes up a street and city for this, which orders then accept.
COUNTRY = "NL"
POSTCODE = "1234AB"
HOUSE_NUMBER = "1"


class GuestFactory:
    """Makes guests with an email address that nobody else uses."""

    _first_name = "Test"
    _last_name = "Guest"
    _email = "guest-{unique}@example.com"

    def build(self) -> Guest:
        """Return a new guest."""
        return Guest(
            email=self._email.format(unique=secrets.token_hex(8)),
            first_name=self._first_name,
            last_name=self._last_name,
        )


# --- Penetration-test data -------------------------------------------------

# A tiny total sent with an order, which the server must compute itself and ignore. TC-0583.
TINY_TOTAL = Decimal("0.01")
TAMPERED_ORDER_EXTRA: dict[str, Json] = {"total": "0.01", "total_paid": "0.01"}
