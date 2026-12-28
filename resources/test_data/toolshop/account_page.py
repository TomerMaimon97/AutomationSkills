"""Test data for the My account page."""

from resources.test_data.toolshop.register_page import BROKEN_PASSWORDS
from resources.test_data.toolshop.users_page import PasswordFactory
from resources.types.toolshop.account_page import ProtectedField, RefusedChange
from utilities.types.json import Json

ACCOUNT_TITLE = "My account"
MOCKED_CUSTOMER: Json = {
    "id": "mocked",
    "first_name": "Mocked",
    "last_name": "Customer",
    "email": "mocked@example.com",
}

# Differs from the number that every new account gets.
NEW_PHONE = "0201234567"
NEW_STREET = "Changed Street 2"
HOUSE_NUMBER = "4711"

PROFILE_UPDATED = "Your profile is successfully updated!"
PASSWORD_UPDATED = "Your password is successfully updated!"  # noqa: S105 - a message
WRONG_CURRENT_PASSWORD = "current password does not match"  # noqa: S105 - part of a message

FAVORITE_ADDED = "Product added to your favorites list."
FAVORITE_REPEATED = "Product already in your favorites list."
NO_FAVORITES = "There are no favorites yet."

# TC-0168
REFUSED_CHANGES = (
    *(
        RefusedChange(name=broken.name, new=broken.password, reason=broken.rule)
        for broken in BROKEN_PASSWORDS
    ),
    RefusedChange(
        name="different confirmation",
        new=PasswordFactory().build(),
        confirmation=PasswordFactory().build(),
        reason="confirmation does not match",
    ),
    RefusedChange(
        name="current password",
        new=None,
        reason="cannot be same as your current password",
        status=400,
        wrong_fields=frozenset(),
    ),
)

# TC-0193. An untouched account gets 200, and no request for a code.
SIGNED_IN = (200, False)
PROTECTED_FIELDS = (
    ProtectedField(name="enabled", value=False, effect=(403, False)),
    ProtectedField(name="failed_login_attempts", value=5, effect=(423, False)),
    ProtectedField(name="totp_enabled", value=True, effect=(200, True)),
)
# TC-0194
ADMIN_ROLE: dict[str, Json] = {"role": "admin"}

# The answers that show a change was judged: accepted, forbidden or invalid.
DECIDED_STATUSES = (200, 403, 422)

# The field that names the owner of a message.
OWNER_FIELD = "user_id"
