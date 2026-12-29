"""Test data for accounts and signing in."""

import secrets
from dataclasses import replace
from datetime import date
from string import ascii_lowercase, ascii_uppercase, digits
from typing import ClassVar

from resources.types.toolshop.users_page import (
    Account,
    AccountField,
    Address,
    BrokenPassword,
    CharacterKind,
    PasswordRecipe,
)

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


# None of these needs escaping in JSON, so a search for a password in a body finds it.
SYMBOLS = "!#%*-_"


class PasswordFactory:
    """Makes random passwords, with at least one character of each kind that the shop asks for."""

    _kinds: ClassVar[dict[CharacterKind, str]] = {
        CharacterKind.UPPERCASE: ascii_uppercase,
        CharacterKind.LOWERCASE: ascii_lowercase,
        CharacterKind.NUMBER: digits,
        CharacterKind.SYMBOL: SYMBOLS,
    }

    def build(self, length: int = 20, *, without: CharacterKind | None = None) -> str:
        """Return a new password. One kind can be left out, to break only that rule."""
        kinds = [characters for kind, characters in self._kinds.items() if kind is not without]
        characters = [secrets.choice(kind) for kind in kinds]
        characters += [secrets.choice("".join(kinds)) for _ in range(length - len(kinds))]
        secrets.SystemRandom().shuffle(characters)
        return "".join(characters)

    def broken(self, recipe: PasswordRecipe) -> BrokenPassword:
        """Return a new password that breaks the rule of a recipe."""
        password = self.build(recipe.length, without=recipe.without)
        return BrokenPassword(name=recipe.name, password=password, rule=recipe.rule)


class AccountFactory:
    """Makes accounts that nobody else uses. Nothing is registered."""

    _first_name = "Test"
    _last_name = "Customer-{unique}"
    _email = "customer-{unique}@example.com"
    _phone = "0987654321"
    _born = date(1990, 1, 1)

    def build(self) -> Account:
        """Return a new account with a unique name, email and password."""
        return Account(
            first_name=self._first_name,
            last_name=self._last_name.format(unique=secrets.token_hex(4)),
            dob=self._born,
            phone=self._phone,
            email=self._email.format(unique=secrets.token_hex(8)),
            password=PasswordFactory().build(),
            address=ADDRESS,
        )

    def with_wrong_password(self, account: Account) -> Account:
        """Return the same account with a password that is not its own."""
        return replace(account, password=PasswordFactory().build())

    def with_length(self, account: Account, field: AccountField, length: int) -> Account:
        """Return the same account with a new value of exactly this length in one field."""
        match field:
            case AccountField.FIRST_NAME:
                return replace(account, first_name=secrets.token_hex(length)[:length])
            case AccountField.LAST_NAME:
                return replace(account, last_name=secrets.token_hex(length)[:length])
            case AccountField.PASSWORD:
                return replace(account, password=PasswordFactory().build(length))
