"""What shoppers enter at the checkout, and made-up answers for it."""

from dataclasses import dataclass
from enum import StrEnum

from utilities.types.json import Json


class AddressField(StrEnum):
    """Fields of the billing address, all required, as the page names them."""

    COUNTRY = "country"
    POSTCODE = "postal_code"
    HOUSE_NUMBER = "house_number"
    STREET = "street"
    CITY = "city"
    STATE = "state"


@dataclass(frozen=True, slots=True, kw_only=True)
class BillingAddress:
    """A billing address that exists only in a test."""

    country: str
    postcode: str
    house_number: str
    street: str
    city: str
    state: str

    @property
    def fields(self) -> dict[AddressField, str]:
        """What to enter in each field."""
        return {
            AddressField.COUNTRY: self.country,
            AddressField.POSTCODE: self.postcode,
            AddressField.HOUSE_NUMBER: self.house_number,
            AddressField.STREET: self.street,
            AddressField.CITY: self.city,
            AddressField.STATE: self.state,
        }

    @property
    def lookup_query(self) -> dict[str, str]:
        """What the page must ask the postcode lookup."""
        return {
            "country": self.country,
            "postcode": self.postcode,
            "house_number": self.house_number,
        }

    def as_json(self) -> Json:
        """Return the address as the postcode lookup would find it."""
        return {
            **self.lookup_query,
            "street": self.street,
            "city": self.city,
            "state": self.state,
        }


@dataclass(frozen=True, slots=True, kw_only=True)
class QuantityCase:
    """A quantity outside the allowed range, and what it becomes."""

    entered: str
    corrected: int
    message: str


@dataclass(frozen=True, slots=True, kw_only=True)
class RefusedOrder:
    """A way in which an order fails. Without a status, the connection breaks."""

    name: str
    status: int | None
