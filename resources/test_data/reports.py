"""Data for testing what reaches the Allure report."""

from resources.names import HIDDEN_VALUE
from utilities.allure_report import Json

WITH_SECRETS: Json = {
    "email": "a@example.com",
    "Password": "p",
    "headers": [{"Authorization": "Bearer x"}, {"accept": "json"}],
    "access_token": "t",
}
SECRETS_HIDDEN: Json = {
    "email": "a@example.com",
    "Password": HIDDEN_VALUE,
    "headers": [{"Authorization": HIDDEN_VALUE}, {"accept": "json"}],
    "access_token": HIDDEN_VALUE,
}
