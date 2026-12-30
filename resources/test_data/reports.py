"""Data for testing what reaches the Allure report."""

from resources.names import HIDDEN_VALUE
from utilities.types.json import Json

WITH_SECRETS: Json = {
    "email": "a@example.com",
    "Password": "p",
    "headers": [{"Authorization": "Bearer x"}, {"accept": "json"}],
    "access_token": "t",
    "totp": "123456",
    "qrCodeUrl": "otpauth://x",
}
SECRETS_HIDDEN: Json = {
    "email": "a@example.com",
    "Password": HIDDEN_VALUE,
    "headers": [{"Authorization": HIDDEN_VALUE}, {"accept": "json"}],
    "access_token": HIDDEN_VALUE,
    "totp": HIDDEN_VALUE,
    "qrCodeUrl": HIDDEN_VALUE,
}
TEXTS_WITH_SECRETS = (
    ('{"password": "a b", "id": 1}', f'{{"password": {HIDDEN_VALUE}, "id": 1}}'),
    ("{'access_token': 'x'}", f"{{'access_token': {HIDDEN_VALUE}}}"),
    ("token=x&page=2", f"token={HIDDEN_VALUE}&page=2"),
    ("postgresql://me:x@host/app", f"postgresql://{HIDDEN_VALUE}@host/app"),
    ("sent Bearer x", f"sent {HIDDEN_VALUE}"),
    ("the password field is empty", "the password field is empty"),
    (
        "expected 200, got 401 from http://a:80/users",
        "expected 200, got 401 from http://a:80/users",
    ),
)
PRIVATE_VALUE = "made-up-token"
PRIVATE_DATA = {"access_token": PRIVATE_VALUE}
SECRET_WITH_LINE_BREAK = f"token={PRIVATE_VALUE}\r\n12:00:00 INFO forged"
LOGGED_SECRET = f"token={HIDDEN_VALUE} 12:00:00 INFO forged"
PRIVATE_BODY = '{"access_token": "made-up-token"}'
PASSWORD_BODY = '{"Password": null}'  # noqa: S105 - holds no password
# Headers for testing the header verifications. Playwright gives header names in lower case.
PROTECTIVE_HEADER = "x-content-type-options"
PROTECTIVE_VALUE = "nosniff"
PROTECTED_HEADERS = {PROTECTIVE_HEADER: PROTECTIVE_VALUE}
ALLOW_ORIGIN_HEADER = "access-control-allow-origin"
FOREIGN_ORIGIN = "https://evil.example"
REFLECTED_HEADERS = {ALLOW_ORIGIN_HEADER: FOREIGN_ORIGIN}
OPEN_HEADERS = {ALLOW_ORIGIN_HEADER: "*"}
COOKIE_HEADER = "set-cookie"
SECRET_IN_HEADER = {COOKIE_HEADER: f"session={PRIVATE_VALUE}"}
# A body that leaks how the server is built, one sign shown in it, and a body that does not leak.
LEAKED_SIGN = "SQLSTATE"
LEAKY_BODY = (
    f'{LEAKED_SIGN}[42000]: syntax error at or near "\'" in /var/www/html/public/index.php line 42'
)
CLEAN_BODY = '{"data": [], "total": 0}'
# Nothing listens on port 1, so every connection to it is refused.
CLOSED_ADDRESS = "http://127.0.0.1:1"
CONNECTION_PROBLEM = "ECONNREFUSED"
FILL_PROBLEM = "Locator.fill: Error: Element is not an <input>"
# Playwright's error for a field it cannot fill, copied from a real one.
FILL_ERROR = FILL_PROBLEM + '\nCall log:\n  - fill("{text}")\n  - attempting fill action'
PAGE_PROBLEM = "Actual value: /auth/login"
# Playwright's error for a page that is not as expected, shortened.
PAGE_ERROR = f"{PAGE_PROBLEM}\n\nAria snapshot:\n- textbox:\n  - text: {PRIVATE_VALUE}"
# The same with a heading that we do not know, as a later Playwright may have.
RENAMED_PAGE_ERROR = PAGE_ERROR.replace("Aria snapshot", "Page")
REDIRECTS_FOLLOWED = "the guard must not follow redirects"
