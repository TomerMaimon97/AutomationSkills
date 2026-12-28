"""Orders that tests place."""

from dataclasses import dataclass
from enum import StrEnum

from resources.types.toolshop.payment_page import Payment
from resources.types.toolshop.users_page import Address
from utilities.types.json import Json


class OrderStatus(StrEnum):
    """How far the shop is with an order."""

    AWAITING_FULFILLMENT = "AWAITING_FULFILLMENT"
    ON_HOLD = "ON_HOLD"


@dataclass(frozen=True, slots=True, kw_only=True)
class Guest:
    """Someone who orders without an account."""

    email: str
    first_name: str
    last_name: str

    @property
    def full_name(self) -> str:
        """The name as one text."""
        return f"{self.first_name} {self.last_name}"


@dataclass(frozen=True, slots=True, kw_only=True)
class Order:
    """An order of everything in one cart."""

    cart_id: str
    address: Address
    payment: Payment

    def as_json(self) -> dict[str, Json]:
        """Return the order as the API expects it from a signed-in customer."""
        return {
            "cart_id": self.cart_id,
            "billing_street": self.address.street,
            "billing_city": self.address.city,
            "billing_state": self.address.state,
            "billing_country": self.address.country,
            "billing_postal_code": self.address.postal_code,
            **self.payment.as_json(),
        }

    def as_guest_json(self, guest: Guest) -> dict[str, Json]:
        """Return the order as the API expects it from a guest."""
        return {
            **self.as_json(),
            "guest_email": guest.email,
            "guest_first_name": guest.first_name,
            "guest_last_name": guest.last_name,
        }
