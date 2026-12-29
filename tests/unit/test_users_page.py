"""Tests that the API's users page keeps secrets out of its errors."""

from collections.abc import Callable

import pytest

from resources.names import ApiPath
from resources.test_data.reports import CLOSED_ADDRESS, CONNECTION_PROBLEM, PRIVATE_VALUE
from resources.test_data.toolshop.contact_page import EMPTY_TEXT_FILE
from resources.types.toolshop.account_page import PasswordChange
from src.backend.pages.toolshop.users_page import UsersPage
from utilities.integrations.playwright_utils.playwright_api import ApiClient
from utilities.types.response import Response
from utilities.verifications.verify import Verify


@pytest.mark.parametrize(
    ("call", "path"),
    [
        (lambda users: users.me(PRIVATE_VALUE), ApiPath.ME),
        (lambda users: users.log_out(PRIVATE_VALUE), ApiPath.LOGOUT),
        (lambda users: users.set_up_totp(PRIVATE_VALUE), ApiPath.TOTP_SETUP),
        (lambda users: users.verify_totp(PRIVATE_VALUE, PRIVATE_VALUE), ApiPath.TOTP_VERIFY),
        (lambda users: users.list_all(PRIVATE_VALUE), ApiPath.USERS),
        (
            lambda users: users.change_password(
                PasswordChange(
                    current=PRIVATE_VALUE, new=PRIVATE_VALUE, confirmation=PRIVATE_VALUE
                ),
                PRIVATE_VALUE,
            ),
            ApiPath.CHANGE_PASSWORD,
        ),
        (
            lambda users: users.api.post_file(ApiPath.ME, EMPTY_TEXT_FILE, PRIVATE_VALUE),
            ApiPath.ME,
        ),
    ],
    ids=["me", "log_out", "set_up_totp", "verify_totp", "list_all", "change_password", "a file"],
)
def test_a_lost_connection_does_not_show_the_token(
    connect_api: Callable[[str | None], ApiClient],
    call: Callable[[UsersPage], Response],
    path: ApiPath,
) -> None:
    """When the connection is lost, the error names the request but not its token or password."""
    with pytest.raises(ConnectionError) as caught:
        call(UsersPage(connect_api(CLOSED_ADDRESS)))

    Verify.items(str(caught.value)).includes(path).includes(CONNECTION_PROBLEM)
    Verify.items(str(caught.value)).excludes(PRIVATE_VALUE)
    # Otherwise the original error, with the token, is printed as well.
    Verify.value(caught.value.__context__).equals(None)
    # Pytest prints the arguments of the function that failed.
    Verify.items(str(caught.traceback[-1].frame.f_locals)).excludes(PRIVATE_VALUE)
