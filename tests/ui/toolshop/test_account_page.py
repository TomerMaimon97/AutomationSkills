"""UI tests of the Toolshop account pages."""

import pytest

from resources.messages import Check
from resources.names import Defect
from src.backend.pages.toolshop.users_page import UsersPage
from src.backend.types.toolshop.users_page import AccessToken
from src.frontend.pages.toolshop.account_page import AccountPage
from src.frontend.pages.toolshop.login_page import LoginPage
from utilities.known_defect import KnownDefect
from utilities.verifications import (
    ElementVerifier,
    PageVerifier,
    ResponseVerifier,
)


@pytest.mark.security
@pytest.mark.requires_feature("users")
@pytest.mark.testcase("TC-0019")
@pytest.mark.requirement("LOGIN-07")
def test_account_needs_a_new_sign_in_after_signing_out(
    signed_in_account_page: AccountPage, login_page: LoginPage
) -> None:
    signed_in_account_page.sign_out()
    PageVerifier(login_page.page).is_at(LoginPage.path)

    signed_in_account_page.open()

    PageVerifier(login_page.page).is_at(LoginPage.path)
    ElementVerifier(login_page.password, Check.PASSWORD_FIELD).is_visible()


@pytest.mark.security
@pytest.mark.requires_feature("users")
@pytest.mark.testcase("TC-0020")
@pytest.mark.requirement("LOGIN-08")
def test_signing_out_in_the_shop_invalidates_the_token(
    signed_in_account_page: AccountPage, session: AccessToken, users_page: UsersPage
) -> None:
    ResponseVerifier(users_page.me(session.access_token)).has_status(200)

    signed_in_account_page.sign_out()
    PageVerifier(signed_in_account_page.page).is_at(LoginPage.path)

    after = users_page.me(session.access_token)
    with KnownDefect(Defect.LOGIN_SIGN_OUT):
        ResponseVerifier(after).has_status(401)
