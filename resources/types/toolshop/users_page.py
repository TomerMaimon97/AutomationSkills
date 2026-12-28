"""Accounts that tests create."""

from dataclasses import dataclass, field
from datetime import date
from enum import StrEnum

from utilities.types.json import Json


class AccountField(StrEnum):
    """Fields of an account whose length has a limit, as the API names them."""

    FIRST_NAME = "first_name"
    LAST_NAME = "last_name"
    PASSWORD = "password"  # noqa: S105 - the name of a field, not a password


@dataclass(frozen=True, slots=True, kw_only=True)
class Address:
    """A postal address."""

    street: str
    city: str
    state: str
    country: str
    postal_code: str
    # Left out of a registration when there is none.
    house_number: str | None = None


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
        return {**self.as_profile_json(), "password": self.password}

    def as_profile_json(self) -> dict[str, Json]:
        """Return everything except the password, as replacing a profile expects it."""
        house_number = self.address.house_number
        return {
            "first_name": self.first_name,
            "last_name": self.last_name,
            "dob": self.dob.isoformat(),
            "phone": self.phone,
            "email": self.email,
            "address": {
                "street": self.address.street,
                "city": self.address.city,
                "state": self.address.state,
                "country": self.address.country,
                "postal_code": self.address.postal_code,
                **({} if house_number is None else {"house_number": house_number}),
            },
        }


@dataclass(frozen=True, slots=True, kw_only=True)
class BrokenPassword:
    """A password that breaks one rule, and words with which the API names the rule."""

    name: str
    password: str = field(repr=False)
    rule: str


@dataclass(frozen=True, slots=True, kw_only=True)
class TotpAccount:
    """An account with TOTP enabled, and the secret that makes its codes."""

    account: Account
    secret: str = field(repr=False)
