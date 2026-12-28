"""Tests that the API's users page keeps secrets out of its errors."""

from collections.abc import Callable

import pytest

from resources.names import ApiPath
from resources.test_data.reports import CLOSED_ADDRESS, CONNECTION_PROBLEM, PRIVATE_VALUE
from src.backend.pages.toolshop.users_page import UsersPage
from utilities.integrations.playwright_utils.playwright_api import ApiClient
from utilities.types.response import Response
from utilities.verifications import ItemsVerifier, ValueVerifier


@pytest.mark.parametrize(
    ("call", "path"),
    [
        (lambda users: users.me(PRIVATE_VALUE), ApiPath.ME),
        (lambda users: users.log_out(PRIVATE_VALUE), ApiPath.LOGOUT),
        (lambda users: users.set_up_totp(PRIVATE_VALUE), ApiPath.TOTP_SETUP),
        (lambda users: users.verify_totp(PRIVATE_VALUE, PRIVATE_VALUE), ApiPath.TOTP_VERIFY),
    ],
    ids=["me", "log_out", "set_up_totp", "verify_totp"],
)
def test_a_lost_connection_does_not_show_the_token(
    connect_api: Callable[[str | None], ApiClient],
    call: Callable[[UsersPage], Response],
    path: ApiPath,
) -> None:
    with pytest.raises(ConnectionError) as caught:
        call(UsersPage(connect_api(CLOSED_ADDRESS)))

    ItemsVerifier(str(caught.value)).includes(path).includes(CONNECTION_PROBLEM)
    ItemsVerifier(str(caught.value)).excludes(PRIVATE_VALUE)
    # Otherwise the original error, with the token, is printed as well.
    ValueVerifier(caught.value.__context__).equals(None)
    # Pytest prints the arguments of the function that failed.
    ItemsVerifier(str(caught.traceback[-1].frame.f_locals)).excludes(PRIVATE_VALUE)
