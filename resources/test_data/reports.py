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
PRIVATE_VALUE = "made-up-token"
PRIVATE_DATA = {"access_token": PRIVATE_VALUE}
PRIVATE_BODY = '{"access_token": "made-up-token"}'
# Nothing listens on port 1, so every connection to it is refused.
CLOSED_ADDRESS = "http://127.0.0.1:1"
CONNECTION_PROBLEM = "ECONNREFUSED"
