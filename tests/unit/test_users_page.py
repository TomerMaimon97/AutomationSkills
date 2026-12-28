"""Tests that the API's users page keeps secrets out of its errors."""

from collections.abc import Callable
from unittest.mock import create_autospec

import pytest
from playwright.sync_api import APIRequestContext, APIResponse, Error

from resources.names import ApiPath
from resources.test_data.reports import CONNECTION_ERROR, CONNECTION_PROBLEM, PRIVATE_VALUE
from src.backend.pages.toolshop.users_page import UsersPage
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
    call: Callable[[UsersPage], APIResponse], path: ApiPath
) -> None:
    request = create_autospec(APIRequestContext, instance=True)
    for method in (request.fetch, request.get, request.post):
        method.side_effect = Error(CONNECTION_ERROR)

    with pytest.raises(ConnectionError) as caught:
        call(UsersPage(request))

    ItemsVerifier(str(caught.value)).includes(path).includes(CONNECTION_PROBLEM)
    ItemsVerifier(str(caught.value)).excludes(PRIVATE_VALUE)
    # Otherwise the original error, with the token, is printed as well.
    ValueVerifier(caught.value.__context__).equals(None)
