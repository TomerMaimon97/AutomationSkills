"""Fixtures for the Toolshop pages."""

import pytest

from resources.test_data.toolshop.users_page import AccountFactory
from resources.types.toolshop.users_page import Account, TotpAccount
from src.backend.pages.toolshop.products_page import ProductsPage
from src.backend.pages.toolshop.users_page import UsersPage
from src.backend.types.toolshop.users_page import AccessToken, TotpSetup
from src.frontend.pages.toolshop.account_page import AccountPage
from src.frontend.pages.toolshop.forgot_password_page import ForgotPasswordPage
from src.frontend.pages.toolshop.home_page import HomePage
from src.frontend.pages.toolshop.invoices_page import InvoicesPage
from src.frontend.pages.toolshop.login_page import LoginPage
from utilities.integrations.playwright_utils.playwright_api import ApiClient
from utilities.integrations.playwright_utils.playwright_browser import BrowserPage
from utilities.totp import TotpGenerator
from utilities.verifications import ResponseVerifier


@pytest.fixture
def products_page(api: ApiClient) -> ProductsPage:
    """Return the API's products page."""
    return ProductsPage(api)


@pytest.fixture
def users_page(api: ApiClient) -> UsersPage:
    """Return the API's users page."""
    return UsersPage(api)


@pytest.fixture
def account(users_page: UsersPage) -> Account:
    """Register a new account that only this test uses."""
    account = AccountFactory().build()
    ResponseVerifier(users_page.register(account)).has_status(201)
    return account


@pytest.fixture
def session(users_page: UsersPage, account: Account) -> AccessToken:
    """Sign the test's new account in through the API."""
    return ResponseVerifier(users_page.log_in(account)).has_status(200).fits(AccessToken)


@pytest.fixture
def totp_account(users_page: UsersPage, account: Account, session: AccessToken) -> TotpAccount:
    """Turn on TOTP for the test's new account."""
    setup = ResponseVerifier(users_page.set_up_totp(session.access_token)).has_status(200)
    secret = setup.fits(TotpSetup).secret
    verified = users_page.verify_totp(session.access_token, TotpGenerator(secret).code())
    ResponseVerifier(verified).has_status(200)
    return TotpAccount(account=account, secret=secret)


@pytest.fixture
def home_page(browser_page: BrowserPage) -> HomePage:
    """Return the shop's home page, not opened yet."""
    return HomePage(browser_page)


@pytest.fixture
def login_page(browser_page: BrowserPage) -> LoginPage:
    """Return the shop's login page, not opened yet."""
    return LoginPage(browser_page)


@pytest.fixture
def forgot_password_page(browser_page: BrowserPage) -> ForgotPasswordPage:
    """Return the shop's forgot-password page, not opened yet."""
    return ForgotPasswordPage(browser_page)


@pytest.fixture
def account_page(browser_page: BrowserPage) -> AccountPage:
    """Return the shop's My account page, not opened yet."""
    return AccountPage(browser_page)


@pytest.fixture
def signed_in_account_page(
    login_page: LoginPage, account_page: AccountPage, session: AccessToken
) -> AccountPage:
    """Return the My account page, opened with the session of the test's new account."""
    login_page.open()
    login_page.use_session(session.access_token)
    account_page.open()
    return account_page


@pytest.fixture
def invoices_page(browser_page: BrowserPage) -> InvoicesPage:
    """Return the shop's invoices page, not opened yet."""
    return InvoicesPage(browser_page)
