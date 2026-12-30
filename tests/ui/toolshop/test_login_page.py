"""UI tests of the Toolshop login page."""

import pytest

from resources.messages import Check
from resources.names import Key, UrlPattern
from resources.test_data.toolshop.account_page import ACCOUNT_TITLE
from resources.test_data.toolshop.login_page import INVALID_CODE, INVALID_LOGIN
from resources.test_data.toolshop.users_page import AccountFactory
from resources.types.toolshop.users_page import Account, TotpAccount
from tests.fixtures.toolshop_manager import ToolshopManager
from utilities.security.totp import TotpGenerator
from utilities.verifications.verify import Verify


@pytest.mark.smoke
@pytest.mark.testcase("TC-0013")
def test_signing_in_opens_my_account(toolshop: ToolshopManager, account: Account) -> None:
    """A customer who signs in arrives at their own account."""
    toolshop.ui.login.open()
    toolshop.ui.login.sign_in(account)

    Verify.page(toolshop.ui.page).is_at(toolshop.ui.account.path)
    Verify.element(toolshop.ui.account.title, Check.PAGE_TITLE).has_texts([ACCOUNT_TITLE])
    Verify.element(toolshop.ui.account.menu, Check.ACCOUNT_MENU).has_texts([account.full_name])


@pytest.mark.smoke
@pytest.mark.prod_safe
@pytest.mark.testcase("TC-0014")
def test_failed_sign_in_shows_an_error(toolshop: ToolshopManager) -> None:
    """Signing in with an unknown account shows an error, and stays on the login page."""
    toolshop.ui.login.open()
    with toolshop.network.expect_response(UrlPattern.LOGIN) as answer:
        toolshop.ui.login.sign_in(AccountFactory().build())

    Verify.response(answer.value).has_status(401)
    Verify.element(toolshop.ui.login.error, Check.ERROR).has_texts([INVALID_LOGIN])
    Verify.page(toolshop.ui.page).is_at(toolshop.ui.login.path)


@pytest.mark.requires_feature("totp")
@pytest.mark.testcase("TC-0025")
def test_valid_totp_code_completes_the_sign_in(
    toolshop: ToolshopManager, totp_account: TotpAccount
) -> None:
    """With two-step sign-in, the session starts only after a valid code.

    Flow: sign in with the password, check that there is no session yet, enter the code.
    """
    toolshop.ui.login.open()
    toolshop.ui.login.sign_in(totp_account.account)

    Verify.element(toolshop.ui.login.code, Check.CODE_FIELD).is_visible()
    Verify.value(toolshop.ui.login.has_session, Check.SESSION_STORED).equals(expected=False)

    toolshop.ui.login.enter_code(TotpGenerator(totp_account.secret).code())

    Verify.page(toolshop.ui.page).is_at(toolshop.ui.account.path)
    Verify.element(toolshop.ui.account.title, Check.PAGE_TITLE).has_texts([ACCOUNT_TITLE])
    Verify.value(toolshop.ui.login.has_session, Check.SESSION_STORED).equals(expected=True)


@pytest.mark.security
@pytest.mark.requires_feature("totp")
@pytest.mark.testcase("TC-0026")
def test_wrong_totp_code_is_refused(toolshop: ToolshopManager, totp_account: TotpAccount) -> None:
    """A wrong code is refused, and starts no session."""
    toolshop.ui.login.open()
    toolshop.ui.login.sign_in(totp_account.account)
    toolshop.ui.login.enter_code(TotpGenerator(totp_account.secret).wrong_code())

    Verify.element(toolshop.ui.login.error, Check.ERROR).has_texts([INVALID_CODE])
    Verify.page(toolshop.ui.page).is_at(toolshop.ui.login.path)
    Verify.value(toolshop.ui.login.has_session, Check.SESSION_STORED).equals(expected=False)


@pytest.mark.testcase("TC-0028")
def test_sign_in_works_with_the_keyboard_only(toolshop: ToolshopManager, account: Account) -> None:
    """A customer can sign in with only the keyboard.

    Flow: type the email, press Tab, type the password, press Enter.
    """
    toolshop.ui.login.open()
    toolshop.ui.login.email.fill(account.email)
    Verify.element(toolshop.ui.login.email, Check.EMAIL_FIELD).is_focused()

    toolshop.ui.page.press(Key.TAB)
    Verify.element(toolshop.ui.login.password, Check.PASSWORD_FIELD).is_focused()
    toolshop.ui.login.password.fill_secret(account.password)
    toolshop.ui.page.press(Key.ENTER)

    Verify.page(toolshop.ui.page).is_at(toolshop.ui.account.path)
    Verify.element(toolshop.ui.account.title, Check.PAGE_TITLE).has_texts([ACCOUNT_TITLE])
