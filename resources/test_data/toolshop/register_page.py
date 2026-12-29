"""Test data for registering."""

from pathlib import Path

from resources.test_data.toolshop.users_page import PasswordFactory
from resources.types.toolshop.register_page import MissingDetail, ScannedRule, WrongDetail
from resources.types.toolshop.users_page import (
    AccountField,
    FormPasswordRecipe,
    NameLimit,
    PasswordRecipe,
)
from utilities.integrations.pandas_utils.pandas_table import PandasTable
from utilities.types.accessibility import Violation

EMAIL_TAKEN = "A customer with this email address already exists."

# On a public list of leaked passwords, and good in every other way.
LEAKED_PASSWORD = "Password1!"  # noqa: S105 - known to everyone, and no account has it
ANOTHER_PASSWORD_NEEDED = "Please choose a different password."  # noqa: S105 - a message

# TC-0157: the longest names that the API accepts.
NAME_LIMITS = tuple(
    (row.field, row.limit)
    for row in PandasTable(
        Path(__file__).with_name("register_page_name_limits.csv"), NameLimit
    ).rows()
)
SHORTEST_PASSWORD = 8
# TC-0156
ACCEPTED_LENGTHS = ((AccountField.PASSWORD, SHORTEST_PASSWORD), *NAME_LIMITS)

# TC-0155 and TC-0168. Each one breaks a single rule.
BROKEN_PASSWORDS = tuple(
    PasswordFactory().broken(recipe)
    for recipe in PandasTable(
        Path(__file__).with_name("register_page_broken_passwords.csv"), PasswordRecipe
    ).rows()
)

# TC-0159. The words that the form should use, those it uses instead, and that defect. A
# third wording fails the test, because someone must judge whether it is a repair.
PASSWORDS_REFUSED_BY_FORM = tuple(
    (PasswordFactory().broken(recipe), recipe.wrong_text, recipe.defect)
    for recipe in PandasTable(
        Path(__file__).with_name("register_page_form_passwords.csv"), FormPasswordRecipe
    ).rows()
)

# TC-0152. The date and the password name other rules too.
MISSING_DETAILS = PandasTable(
    Path(__file__).with_name("register_page_missing_details.csv"), MissingDetail
).rows()

# TC-0160
WRONG_DETAILS = PandasTable(
    Path(__file__).with_name("register_page_wrong_details.csv"), WrongDetail
).rows()

# TC-0161. Rules that a known defect breaks. The last case is every rule together.
SCANNED_RULES = PandasTable(
    Path(__file__).with_name("register_page_scanned_rules.csv"), ScannedRule
).rows()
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
