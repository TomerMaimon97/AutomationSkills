"""Changes to an account that tests try."""

from dataclasses import dataclass, field

from utilities.types.cells import JsonValue
from utilities.types.json import Json


@dataclass(frozen=True, slots=True, kw_only=True)
class PasswordChange:
    """A request to change a password. None of its values appear in output."""

    current: str = field(repr=False)
    new: str = field(repr=False)
    confirmation: str = field(repr=False)

    def as_json(self) -> Json:
        """Return the request as the API expects it."""
        return {
            "current_password": self.current,
            "new_password": self.new,
            "new_password_confirmation": self.confirmation,
        }


@dataclass(frozen=True, slots=True, kw_only=True)
class RefusedChange:
    """A new password that must be refused, and words with which the API says why."""

    name: str
    # None stands for the password that the account already has.
    new: str | None = field(repr=False)
    # None repeats the new password.
    confirmation: str | None = field(default=None, repr=False)
    reason: str
    status: int = 422
    wrong_fields: frozenset[str] = frozenset({"new_password"})

    def change_from(self, current: str) -> PasswordChange:
        """Return the request for an account with this password."""
        new = self.new or current
        return PasswordChange(current=current, new=new, confirmation=self.confirmation or new)


@dataclass(frozen=True, slots=True, kw_only=True)
class ProtectedField:
    """A field that only the shop may set, and what changing it does to the next sign-in."""

    name: str
    value: JsonValue
    status: int
    asks_for_code: bool

    @property
    def effect(self) -> tuple[int, bool]:
        """The status of the next sign-in, and whether it asks for a code."""
        return self.status, self.asks_for_code
