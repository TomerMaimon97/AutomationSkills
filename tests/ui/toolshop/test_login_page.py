"""UI tests of the Toolshop login page."""

import pytest

from resources.messages import Check
from resources.names import Key, UrlPattern
from resources.test_data.toolshop.account_page import ACCOUNT_TITLE
from resources.test_data.toolshop.login_page import INVALID_CODE, INVALID_LOGIN
from resources.test_data.toolshop.users_page import AccountFactory
from resources.types.toolshop.users_page import Account, TotpAccount
from src.frontend.pages.toolshop.account_page import AccountPage
from src.frontend.pages.toolshop.login_page import LoginPage
from utilities.integrations.playwright_utils.playwright_browser import BrowserNetwork
from utilities.totp import TotpGenerator
from utilities.verifications import (
    ElementVerifier,
    PageVerifier,
    ResponseVerifier,
    ValueVerifier,
)


@pytest.mark.smoke
@pytest.mark.requires_feature("users")
@pytest.mark.testcase("TC-0013")
@pytest.mark.requirement("LOGIN-01")
def test_signing_in_opens_my_account(
    login_page: LoginPage, account_page: AccountPage, account: Account
) -> None:
    login_page.open()
    login_page.sign_in(account)

    PageVerifier(account_page.page).is_at(AccountPage.path)
    ElementVerifier(account_page.title, Check.PAGE_TITLE).has_texts([ACCOUNT_TITLE])
    ElementVerifier(account_page.menu, Check.ACCOUNT_MENU).has_texts([account.full_name])


@pytest.mark.smoke
@pytest.mark.prod_safe
@pytest.mark.requires_feature("users")
@pytest.mark.testcase("TC-0014")
@pytest.mark.requirement("LOGIN-03")
def test_failed_sign_in_shows_an_error(network: BrowserNetwork, login_page: LoginPage) -> None:
    login_page.open()
    with network.expect_response(UrlPattern.LOGIN) as answer:
        login_page.sign_in(AccountFactory().build())

    ResponseVerifier(answer.value).has_status(401)
    ElementVerifier(login_page.error, Check.ERROR).has_texts([INVALID_LOGIN])
    PageVerifier(login_page.page).is_at(LoginPage.path)


@pytest.mark.requires_feature("users", "totp")
@pytest.mark.testcase("TC-0025")
@pytest.mark.requirement("LOGIN-15", "LOGIN-16")
def test_valid_totp_code_completes_the_sign_in(
    login_page: LoginPage, account_page: AccountPage, totp_account: TotpAccount
) -> None:
    login_page.open()
    login_page.sign_in(totp_account.account)

    ElementVerifier(login_page.code, Check.CODE_FIELD).is_visible()
    ValueVerifier(login_page.has_session, Check.SESSION_STORED).equals(expected=False)

    login_page.enter_code(TotpGenerator(totp_account.secret).code())

    PageVerifier(account_page.page).is_at(AccountPage.path)
    ElementVerifier(account_page.title, Check.PAGE_TITLE).has_texts([ACCOUNT_TITLE])
    ValueVerifier(login_page.has_session, Check.SESSION_STORED).equals(expected=True)


@pytest.mark.security
@pytest.mark.requires_feature("users", "totp")
@pytest.mark.testcase("TC-0026")
@pytest.mark.requirement("LOGIN-17")
def test_wrong_totp_code_is_refused(login_page: LoginPage, totp_account: TotpAccount) -> None:
    login_page.open()
    login_page.sign_in(totp_account.account)
    login_page.enter_code(TotpGenerator(totp_account.secret).wrong_code())

    ElementVerifier(login_page.error, Check.ERROR).has_texts([INVALID_CODE])
    PageVerifier(login_page.page).is_at(LoginPage.path)
    ValueVerifier(login_page.has_session, Check.SESSION_STORED).equals(expected=False)


@pytest.mark.requires_feature("users")
@pytest.mark.testcase("TC-0028")
@pytest.mark.requirement("LOGIN-01")
def test_sign_in_works_with_the_keyboard_only(
    login_page: LoginPage, account_page: AccountPage, account: Account
) -> None:
    login_page.open()
    login_page.email.fill(account.email)
    ElementVerifier(login_page.email, Check.EMAIL_FIELD).is_focused()

    login_page.page.press(Key.TAB)
    ElementVerifier(login_page.password, Check.PASSWORD_FIELD).is_focused()
    login_page.password.fill_secret(account.password)
    login_page.page.press(Key.ENTER)

    PageVerifier(account_page.page).is_at(AccountPage.path)
    ElementVerifier(account_page.title, Check.PAGE_TITLE).has_texts([ACCOUNT_TITLE])
