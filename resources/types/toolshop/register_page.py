"""What visitors enter to register."""

from dataclasses import dataclass
from enum import StrEnum

from resources.names import Defect


class RegisterField(StrEnum):
    """Fields of the form, all required, as the page names them."""

    FIRST_NAME = "first-name"
    LAST_NAME = "last-name"
    BIRTH_DATE = "dob"
    COUNTRY = "country"
    POSTCODE = "postal_code"
    HOUSE_NUMBER = "house_number"
    STREET = "street"
    CITY = "city"
    STATE = "state"
    PHONE = "phone"
    EMAIL = "email"
    PASSWORD = "password"  # noqa: S105 - the name of a field, not a password


@dataclass(frozen=True, slots=True, kw_only=True)
class WrongDetail:
    """A text that a field must refuse, and the message that says so. Never a password."""

    field: RegisterField
    text: str
    message: str


@dataclass(frozen=True, slots=True, kw_only=True)
class MissingDetail:
    """The message for a field that was left empty."""

    field: RegisterField
    message: str


@dataclass(frozen=True, slots=True, kw_only=True)
class ScannedRule:
    """An accessibility rule and the known defect that breaks it. Without one, every rule."""

    name: str
    rule: str | None
    defect: Defect | None
