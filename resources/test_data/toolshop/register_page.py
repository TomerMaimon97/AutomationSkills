"""Test data for registering."""

from string import ascii_lowercase, ascii_uppercase, digits

from resources.names import Defect
from resources.test_data.toolshop.checkout_page import (
    EMAIL_INVALID,
    EMAIL_MISSING,
    FIRST_NAME_MISSING,
    LAST_NAME_MISSING,
)
from resources.test_data.toolshop.users_page import SYMBOLS, PasswordFactory
from resources.types.toolshop.register_page import RegisterField, WrongDetail
from resources.types.toolshop.users_page import AccountField, BrokenPassword
from utilities.types.accessibility import Violation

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

# TC-0159. The words that the form should use, those it uses instead, and that defect. A
# third wording fails the test, because someone must judge whether it is a repair.
PASSWORDS_REFUSED_BY_FORM = (
    (
        BrokenPassword(
            name="6 characters",
            password=PasswordFactory().build(6),
            rule=str(SHORTEST_PASSWORD),
        ),
        "6 characters",
        Defect.REGISTER_SHORTEST_LENGTH,
    ),
    (
        BrokenPassword(
            name="no symbol",
            password=PasswordFactory().build(without=SYMBOLS),
            rule="symbol",
        ),
        "invalid characters",
        Defect.REGISTER_MISSING_SYMBOL,
    ),
)

# TC-0152. The date and the password name other rules too.
MISSING_DETAILS = {
    RegisterField.FIRST_NAME: FIRST_NAME_MISSING,
    RegisterField.LAST_NAME: LAST_NAME_MISSING,
    RegisterField.BIRTH_DATE: "Date of Birth is required",
    RegisterField.COUNTRY: "Country is required",
    RegisterField.POSTCODE: "Postcode is required",
    RegisterField.HOUSE_NUMBER: "House number is required",
    RegisterField.STREET: "Street is required",
    RegisterField.CITY: "City is required",
    RegisterField.STATE: "State is required",
    RegisterField.PHONE: "Phone is required",
    RegisterField.EMAIL: EMAIL_MISSING,
    RegisterField.PASSWORD: "Password is required",
}

# TC-0160
WRONG_DETAILS = (
    WrongDetail(field=RegisterField.EMAIL, text="abc", message=EMAIL_INVALID),
    WrongDetail(field=RegisterField.PHONE, text="abc", message="Only numbers are allowed."),
)

# TC-0161. Rules that a known defect breaks. The last case is every rule together.
SCANNED_RULES = (
    ("button-name", Defect.REGISTER_UNNAMED_BUTTON),
    ("list", Defect.REGISTER_NESTED_LIST),
    (None, None),
)
# Reviewed defects of the shop. Each one needs its ID here and in the requirements.
KNOWN_VIOLATIONS = frozenset(
    {
        # HOME-DEFECT-04
        Violation(rule="label-content-name-mismatch", element="#language"),
        # REGISTER-DEFECT-03
        Violation(rule="button-name", element=".btn-outline-secondary"),
        # REGISTER-DEFECT-04
        Violation(rule="list", element="#passwordHelp > ul"),
    }
)
