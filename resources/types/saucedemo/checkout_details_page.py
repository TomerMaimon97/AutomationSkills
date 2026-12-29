"""Customer details for a SauceDemo order."""

from dataclasses import dataclass, replace
from enum import StrEnum


@dataclass(frozen=True, slots=True, kw_only=True)
class Customer:
    """Who receives an order."""

    first_name: str
    last_name: str
    postal_code: str


class CustomerField(StrEnum):
    """Fields of a customer, all required."""

    FIRST_NAME = "first_name"
    LAST_NAME = "last_name"
    POSTAL_CODE = "postal_code"


@dataclass(frozen=True, slots=True, kw_only=True)
class MissingDetail:
    """A field that is left empty, and the message that says so."""

    name: str
    field: CustomerField
    reason: str

    def remove_from(self, customer: Customer) -> Customer:
        """Return the customer without this detail."""
        return replace(customer, **{self.field: ""})
