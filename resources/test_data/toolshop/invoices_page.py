"""Test data for the invoices page."""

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
