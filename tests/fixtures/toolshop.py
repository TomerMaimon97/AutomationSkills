"""Fixtures for the Toolshop API and pages."""

from collections.abc import Iterator

import pytest
from playwright.sync_api import APIRequestContext, Page, Playwright

from resources.names import TEST_ID_ATTRIBUTE
from resources.test_data.toolshop.users_page import AccountFactory
from resources.types.toolshop.users_page import Account, TotpAccount
from src.backend.pages.toolshop.products_page import ProductsPage
from src.backend.pages.toolshop.users_page import UsersPage
from src.backend.types.toolshop.users_page import AccessToken, TotpSetup
from src.frontend.pages.toolshop.home_page import HomePage
from src.shared.types.environment import Environment
from utilities.totp import TotpGenerator
from utilities.verifications import ResponseVerifier


@pytest.fixture(scope="session")
def api(playwright: Playwright, environment: Environment) -> Iterator[APIRequestContext]:
    """Send API requests to the chosen environment."""
    context = playwright.request.new_context(base_url=environment.api_url)
    yield context
    context.dispose()


@pytest.fixture
def products_page(api: APIRequestContext) -> ProductsPage:
    """Return the API's products page."""
    return ProductsPage(api)


@pytest.fixture
def users_page(api: APIRequestContext) -> UsersPage:
    """Return the API's users page."""
    return UsersPage(api)


@pytest.fixture
def account(users_page: UsersPage) -> Account:
    """Register a new account that only this test uses."""
    account = AccountFactory().build()
    ResponseVerifier(users_page.register(account)).has_status(201)
    return account


@pytest.fixture
def totp_account(users_page: UsersPage, account: Account) -> TotpAccount:
    """Turn on TOTP for the test's new account."""
    session = ResponseVerifier(users_page.log_in(account)).has_status(200).fits(AccessToken)
    setup = ResponseVerifier(users_page.set_up_totp(session.access_token)).has_status(200)
    secret = setup.fits(TotpSetup).secret
    verified = users_page.verify_totp(session.access_token, TotpGenerator(secret).code())
    ResponseVerifier(verified).has_status(200)
    return TotpAccount(account=account, secret=secret)


@pytest.fixture
def home_page(playwright: Playwright, page: Page) -> HomePage:
    """Return the shop's home page, not opened yet."""
    playwright.selectors.set_test_id_attribute(TEST_ID_ATTRIBUTE)
    return HomePage(page)
