"""Test data for the SauceDemo sign-in page."""

from pathlib import Path
from uuid import uuid4

from resources.types.saucedemo.login_page import PasswordKind, RefusedSignIn, SignInRow, User
from utilities.integrations.pandas_utils.pandas_table import PandasTable

# Not a secret: the sign-in page prints this password, and both users, for every visitor.
_PUBLISHED_PASSWORD = "secret_sauce"  # noqa: S105

STANDARD_USER = User(username="standard_user", password=_PUBLISHED_PASSWORD)
SIGN_IN_REQUIRED = "Epic sadface: You can only access '{path}' when you are logged in."

_PASSWORDS = {
    PasswordKind.PUBLISHED: _PUBLISHED_PASSWORD,
    PasswordKind.RANDOM: uuid4().hex,
    PasswordKind.MISSING: "",
}
# TC-0267
REFUSED_SIGN_INS = tuple(
    RefusedSignIn(
        name=row.name,
        user=User(username=row.username, password=_PASSWORDS[row.password]),
        reason=row.reason,
    )
    for row in PandasTable(
        Path(__file__).with_name("login_page_refused_sign_ins.csv"), SignInRow
    ).rows()
)
