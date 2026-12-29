"""Accounts that tests create."""

from dataclasses import dataclass, field
from datetime import date
from enum import StrEnum

from resources.names import Defect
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


class CharacterKind(StrEnum):
    """The kinds of characters that a password needs, as the tables name them."""

    UPPERCASE = "uppercase letter"
    LOWERCASE = "lowercase letter"
    NUMBER = "number"
    SYMBOL = "symbol"


@dataclass(frozen=True, slots=True, kw_only=True)
class NameLimit:
    """The most characters that a name may have."""

    field: AccountField
    limit: int


@dataclass(frozen=True, slots=True, kw_only=True)
class PasswordRecipe:
    """How to make a password that breaks one rule, and words that name the rule."""

    name: str
    length: int
    without: CharacterKind | None
    rule: str


@dataclass(frozen=True, slots=True, kw_only=True)
class FormPasswordRecipe(PasswordRecipe):
    """A password for the form, which names another rule because of a known defect."""

    wrong_text: str
    defect: Defect


@dataclass(frozen=True, slots=True, kw_only=True)
class BrokenPassword:
    """A password that breaks one rule, and words that name the rule."""

    name: str
    password: str = field(repr=False)
    rule: str


@dataclass(frozen=True, slots=True, kw_only=True)
class TotpAccount:
    """An account with TOTP enabled, and the secret that makes its codes."""

    account: Account
    secret: str = field(repr=False)
