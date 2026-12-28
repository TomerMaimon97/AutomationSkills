"""Test data for registering."""

from string import ascii_lowercase, ascii_uppercase, digits

from resources.test_data.toolshop.users_page import SYMBOLS, PasswordFactory
from resources.types.toolshop.users_page import AccountField, BrokenPassword

EMAIL_TAKEN = "A customer with this email address already exists."

# On a public list of leaked passwords, and good in every other way.
LEAKED_PASSWORD = "Password1!"  # noqa: S105 - known to everyone, and no account has it
ANOTHER_PASSWORD_NEEDED = "Please choose a different password."  # noqa: S105 - a message

# TC-0157: the longest names that the API accepts.
NAME_LIMITS = ((AccountField.FIRST_NAME, 40), (AccountField.LAST_NAME, 20))
SHORTEST_PASSWORD = 8
# TC-0156
ACCEPTED_LENGTHS = ((AccountField.PASSWORD, SHORTEST_PASSWORD), *NAME_LIMITS)

_BOTH_CASES = "at least one uppercase and one lowercase letter"

# TC-0155 and TC-0168. Each one breaks a single rule.
BROKEN_PASSWORDS = (
    BrokenPassword(
        name="7 characters",
        password=PasswordFactory().build(SHORTEST_PASSWORD - 1),
        rule=f"at least {SHORTEST_PASSWORD} characters",
    ),
    BrokenPassword(
        name="no uppercase letter",
        password=PasswordFactory().build(without=ascii_uppercase),
        rule=_BOTH_CASES,
    ),
    BrokenPassword(
        name="no lowercase letter",
        password=PasswordFactory().build(without=ascii_lowercase),
        rule=_BOTH_CASES,
    ),
    BrokenPassword(
        name="no number",
        password=PasswordFactory().build(without=digits),
        rule="at least one number",
    ),
    BrokenPassword(
        name="no symbol",
        password=PasswordFactory().build(without=SYMBOLS),
        rule="at least one symbol",
    ),
)
