"""Test data for the login page."""

from datetime import UTC, datetime

from resources.types.toolshop.login_page import MockedSession

INVALID_LOGIN = "Invalid email or password"
INVALID_CODE = "Invalid TOTP"

EXPIRED_SESSION = MockedSession(expires_at=int(datetime(2000, 1, 1, tzinfo=UTC).timestamp()))
VALID_SESSION = MockedSession(expires_at=int(datetime(2100, 1, 1, tzinfo=UTC).timestamp()))
