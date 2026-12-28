"""UI tests of the Toolshop login page."""

import pytest

from resources.messages import Check
from resources.names import Key, UrlPattern
from resources.test_data.toolshop.account_page import ACCOUNT_TITLE
from resources.test_data.toolshop.login_page import INVALID_CODE, INVALID_LOGIN
from resources.test_data.toolshop.users_page import AccountFactory
from resources.types.toolshop.users_page import Account, TotpAccount
from src.pages.toolshop_pages import ToolshopPages
from utilities.integrations.playwright_utils.playwright_network import BrowserNetwork
from utilities.totp import TotpGenerator
from utilities.verifications.verify import Verify


@pytest.mark.smoke
@pytest.mark.requires_feature("users")
@pytest.mark.testcase("TC-0013")
@pytest.mark.requirement("LOGIN-01")
def test_signing_in_opens_my_account(toolshop: ToolshopPages, account: Account) -> None:
    toolshop.login.open()
    toolshop.login.sign_in(account)

    Verify.page(toolshop.page).is_at(toolshop.account.path)
    Verify.element(toolshop.account.title, Check.PAGE_TITLE).has_texts([ACCOUNT_TITLE])
    Verify.element(toolshop.account.menu, Check.ACCOUNT_MENU).has_texts([account.full_name])


@pytest.mark.smoke
@pytest.mark.prod_safe
@pytest.mark.requires_feature("users")
@pytest.mark.testcase("TC-0014")
@pytest.mark.requirement("LOGIN-03")
def test_failed_sign_in_shows_an_error(network: BrowserNetwork, toolshop: ToolshopPages) -> None:
    toolshop.login.open()
    with network.expect_response(UrlPattern.LOGIN) as answer:
        toolshop.login.sign_in(AccountFactory().build())

    Verify.response(answer.value).has_status(401)
    Verify.element(toolshop.login.error, Check.ERROR).has_texts([INVALID_LOGIN])
    Verify.page(toolshop.page).is_at(toolshop.login.path)


@pytest.mark.requires_feature("users", "totp")
@pytest.mark.testcase("TC-0025")
@pytest.mark.requirement("LOGIN-15", "LOGIN-16")
def test_valid_totp_code_completes_the_sign_in(
    toolshop: ToolshopPages, totp_account: TotpAccount
) -> None:
    toolshop.login.open()
    toolshop.login.sign_in(totp_account.account)

    Verify.element(toolshop.login.code, Check.CODE_FIELD).is_visible()
    Verify.value(toolshop.login.has_session, Check.SESSION_STORED).equals(expected=False)

    toolshop.login.enter_code(TotpGenerator(totp_account.secret).code())

    Verify.page(toolshop.page).is_at(toolshop.account.path)
    Verify.element(toolshop.account.title, Check.PAGE_TITLE).has_texts([ACCOUNT_TITLE])
    Verify.value(toolshop.login.has_session, Check.SESSION_STORED).equals(expected=True)


@pytest.mark.security
@pytest.mark.requires_feature("users", "totp")
@pytest.mark.testcase("TC-0026")
@pytest.mark.requirement("LOGIN-17")
def test_wrong_totp_code_is_refused(toolshop: ToolshopPages, totp_account: TotpAccount) -> None:
    toolshop.login.open()
    toolshop.login.sign_in(totp_account.account)
    toolshop.login.enter_code(TotpGenerator(totp_account.secret).wrong_code())

    Verify.element(toolshop.login.error, Check.ERROR).has_texts([INVALID_CODE])
    Verify.page(toolshop.page).is_at(toolshop.login.path)
    Verify.value(toolshop.login.has_session, Check.SESSION_STORED).equals(expected=False)


@pytest.mark.requires_feature("users")
@pytest.mark.testcase("TC-0028")
@pytest.mark.requirement("LOGIN-01")
def test_sign_in_works_with_the_keyboard_only(toolshop: ToolshopPages, account: Account) -> None:
    toolshop.login.open()
    toolshop.login.email.fill(account.email)
    Verify.element(toolshop.login.email, Check.EMAIL_FIELD).is_focused()

    toolshop.page.press(Key.TAB)
    Verify.element(toolshop.login.password, Check.PASSWORD_FIELD).is_focused()
    toolshop.login.password.fill_secret(account.password)
    toolshop.page.press(Key.ENTER)

    Verify.page(toolshop.page).is_at(toolshop.account.path)
    Verify.element(toolshop.account.title, Check.PAGE_TITLE).has_texts([ACCOUNT_TITLE])
