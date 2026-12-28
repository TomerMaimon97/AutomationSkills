"""Data that the users page of the Toolshop API returns."""

from base64 import urlsafe_b64decode
from dataclasses import dataclass, field

from pydantic import TypeAdapter

from resources.types.toolshop.users_page import Account, Address


@dataclass(frozen=True, slots=True, kw_only=True)
class Customer:
    """A customer, as their own account shows them."""

    id: str | int
    first_name: str
    last_name: str
    email: str


@dataclass(frozen=True, slots=True, kw_only=True)
class Profile(Customer):
    """A customer with the details that tests change."""

    phone: str


@dataclass(frozen=True, slots=True, kw_only=True)
class FullProfile(Profile):
    """A customer with everything that the profile page saves."""

    dob: str
    address: Address


@dataclass(frozen=True, slots=True, kw_only=True)
class SignedInCustomer:
    """A new customer of one test, with a session that ends after five minutes."""

    id: str | int
    account: Account
    token: str = field(repr=False)


@dataclass(frozen=True, slots=True, kw_only=True)
class TokenTimes:
    """When a token was issued and when it expires, in seconds since 1970."""

    iat: int
    exp: int


@dataclass(frozen=True, slots=True, kw_only=True)
class AccessToken:
    """The answer to a completed sign-in."""

    access_token: str = field(repr=False)
    expires_in: int

    @property
    def lifetime(self) -> int:
        """Seconds between issue and expiry, as written in the token itself."""
        payload = self.access_token.split(".")[1]
        padding = "=" * (-len(payload) % 4)
        times = TypeAdapter(TokenTimes).validate_json(urlsafe_b64decode(payload + padding))
        return times.exp - times.iat


@dataclass(frozen=True, slots=True, kw_only=True)
class TotpChallenge:
    """The answer to a right password when the account also needs a TOTP code."""

    requires_totp: bool
    access_token: str = field(repr=False)


@dataclass(frozen=True, slots=True, kw_only=True)
class TotpSetup:
    """The secret from which an account's TOTP codes are made."""

    secret: str = field(repr=False)


@dataclass(frozen=True, slots=True, kw_only=True)
class SignInOutcome:
    """The part of any answer to a sign-in that tells whether it still needs a code."""

    requires_totp: bool = False


@dataclass(frozen=True, slots=True, kw_only=True)
class SignInError:
    """The answer to a refused sign-in."""

    error: str


@dataclass(frozen=True, slots=True, kw_only=True)
class RequestResult:
    """The answer to a request for a new password."""

    success: bool
