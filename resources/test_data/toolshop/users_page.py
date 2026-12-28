"""Test data for accounts and signing in."""

import secrets
from dataclasses import replace
from datetime import date

from resources.types.toolshop.users_page import Account, Address

UNAUTHORIZED = "Unauthorized"
LOCKED = "Account locked, too many failed attempts. Please contact the administrator."

SESSION_SECONDS = 300
# The token's times are whole seconds, so rounding may move them by one.
SESSION_RANGE = range(SESSION_SECONDS - 1, SESSION_SECONDS + 2)

ADDRESS = Address(
    street="Test Street 1",
    city="Testville",
    state="Test State",
    country="NL",
    postal_code="1234AA",
)


class AccountFactory:
    """Makes accounts that nobody else uses. Nothing is registered."""

    _first_name = "Test"
    _last_name = "Customer-{unique}"
    _email = "customer-{unique}@example.com"
    _phone = "0987654321"
    _born = date(1990, 1, 1)
    # One character of each kind that registration asks for. The rest is random.
    _required_characters = "Aa1!"

    def build(self) -> Account:
        """Return a new account with a unique name, email and password."""
        return Account(
            first_name=self._first_name,
            last_name=self._last_name.format(unique=secrets.token_hex(4)),
            dob=self._born,
            phone=self._phone,
            email=self._email.format(unique=secrets.token_hex(8)),
            password=self._random_password(),
            address=ADDRESS,
        )

    def with_wrong_password(self, account: Account) -> Account:
        """Return the same account with a password that is not its own."""
        return replace(account, password=self._random_password())

    def _random_password(self) -> str:
        return self._required_characters + secrets.token_urlsafe(16)
