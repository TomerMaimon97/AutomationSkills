"""Tests that the API's users page keeps secrets out of its errors."""

from enum import StrEnum

import pytest

from resources.names import ApiPath
from resources.test_data.reports import CLOSED_ADDRESS, CONNECTION_PROBLEM, PRIVATE_VALUE
from resources.test_data.toolshop.contact_page import EMPTY_TEXT_FILE
from resources.types.toolshop.account_page import PasswordChange
from src.backend.pages.toolshop.users_page import UsersPage
from utilities.integrations.playwright_utils.playwright_connector import ApiConnector
from utilities.types.response import Response
from utilities.verifications.verify import Verify


class SecretRequest(StrEnum):
    """Requests that carry a token, and some a password too."""

    ME = "me"
    LOG_OUT = "log_out"
    SET_UP_TOTP = "set_up_totp"
    VERIFY_TOTP = "verify_totp"
    LIST_ALL = "list_all"
    CHANGE_PASSWORD = "change_password"  # noqa: S105 - a request, not a password
    FILE = "a file"


PATHS = {
    SecretRequest.ME: ApiPath.ME,
    SecretRequest.LOG_OUT: ApiPath.LOGOUT,
    SecretRequest.SET_UP_TOTP: ApiPath.TOTP_SETUP,
    SecretRequest.VERIFY_TOTP: ApiPath.TOTP_VERIFY,
    SecretRequest.LIST_ALL: ApiPath.USERS,
    SecretRequest.CHANGE_PASSWORD: ApiPath.CHANGE_PASSWORD,
    SecretRequest.FILE: ApiPath.ME,
}
NEW_PASSWORD = PasswordChange(current=PRIVATE_VALUE, new=PRIVATE_VALUE, confirmation=PRIVATE_VALUE)


def send(users: UsersPage, request_: SecretRequest) -> Response:
    """Send one of the requests, with a private value as its token and password."""
    match request_:
        case SecretRequest.ME:
            answer = users.me(PRIVATE_VALUE)
        case SecretRequest.LOG_OUT:
            answer = users.log_out(PRIVATE_VALUE)
        case SecretRequest.SET_UP_TOTP:
            answer = users.set_up_totp(PRIVATE_VALUE)
        case SecretRequest.VERIFY_TOTP:
            answer = users.verify_totp(PRIVATE_VALUE, PRIVATE_VALUE)
        case SecretRequest.LIST_ALL:
            answer = users.list_all(PRIVATE_VALUE)
        case SecretRequest.CHANGE_PASSWORD:
            answer = users.change_password(NEW_PASSWORD, PRIVATE_VALUE)
        case SecretRequest.FILE:
            answer = users.api.post_file(ApiPath.ME, EMPTY_TEXT_FILE, PRIVATE_VALUE)
    return answer


@pytest.mark.parametrize(("request_", "path"), PATHS.items(), ids=list(PATHS))
def test_a_lost_connection_does_not_show_the_token(
    api_connector: ApiConnector, request_: SecretRequest, path: ApiPath
) -> None:
    """When the connection is lost, the error names the request but not its token or password."""
    users = UsersPage(api_connector.connect(CLOSED_ADDRESS))

    with pytest.raises(ConnectionError) as caught:
        send(users, request_)

    Verify.items(str(caught.value)).includes(path).includes(CONNECTION_PROBLEM)
    Verify.items(str(caught.value)).excludes(PRIVATE_VALUE)
    # Otherwise the original error, with the token, is printed as well.
    Verify.value(caught.value.__context__).equals(None)
    # Pytest prints the arguments of the function that failed.
    Verify.items(str(caught.traceback[-1].frame.f_locals)).excludes(PRIVATE_VALUE)
