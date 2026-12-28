"""Test data for the SauceDemo sign-in page."""

from uuid import uuid4

from resources.types.saucedemo.login_page import User

# Not a secret: the sign-in page prints this password, and both users, for every visitor.
_PUBLISHED_PASSWORD = "secret_sauce"  # noqa: S105

STANDARD_USER = User(username="standard_user", password=_PUBLISHED_PASSWORD)
LOCKED_OUT_USER = User(username="locked_out_user", password=_PUBLISHED_PASSWORD)
WRONG_PASSWORD_USER = User(username=STANDARD_USER.username, password=uuid4().hex)
NO_USERNAME_USER = User(username="", password=_PUBLISHED_PASSWORD)
NO_PASSWORD_USER = User(username=STANDARD_USER.username, password="")

LOCKED_OUT = "Epic sadface: Sorry, this user has been locked out."
NO_MATCH = "Epic sadface: Username and password do not match any user in this service"
USERNAME_REQUIRED = "Epic sadface: Username is required"
PASSWORD_REQUIRED = "Epic sadface: Password is required"  # noqa: S105 - a message
SIGN_IN_REQUIRED = "Epic sadface: You can only access '{path}' when you are logged in."
