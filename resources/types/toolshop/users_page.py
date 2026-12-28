"""Accounts that tests create."""

from dataclasses import dataclass, field
from datetime import date

from utilities.types.json import Json


@dataclass(frozen=True, slots=True, kw_only=True)
class Address:
    """A postal address."""

    street: str
    city: str
    state: str
    country: str
    postal_code: str


@dataclass(frozen=True, slots=True, kw_only=True)
class Account:
    """A customer account. Its password never appears in output."""

    first_name: str
    last_name: str
    dob: date
    phone: str
    email: str
    password: str = field(repr=False)
    address: Address

    @property
    def full_name(self) -> str:
        """The name as the shop shows it."""
        return f"{self.first_name} {self.last_name}"

    def as_json(self) -> Json:
        """Return the account as registration expects it."""
        return {
            "first_name": self.first_name,
            "last_name": self.last_name,
            "dob": self.dob.isoformat(),
            "phone": self.phone,
            "email": self.email,
            "password": self.password,
            "address": {
                "street": self.address.street,
                "city": self.address.city,
                "state": self.address.state,
                "country": self.address.country,
                "postal_code": self.address.postal_code,
            },
        }


@dataclass(frozen=True, slots=True, kw_only=True)
class TotpAccount:
    """An account with TOTP enabled, and the secret that makes its codes."""

    account: Account
    secret: str = field(repr=False)
