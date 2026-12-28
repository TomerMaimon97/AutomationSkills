"""Fixtures for the Toolshop pages."""

import pytest

from resources.test_data.toolshop.invoices_page import (
    COUNTRY,
    HOUSE_NUMBER,
    POSTCODE,
    GuestFactory,
)
from resources.test_data.toolshop.users_page import AccountFactory
from resources.types.toolshop.invoices_page import Guest
from resources.types.toolshop.users_page import Account, Address, TotpAccount
from src.backend.pages.toolshop.cart_page import CartPage
from src.backend.pages.toolshop.invoices_page import InvoicesPage as InvoicesApiPage
from src.backend.pages.toolshop.payment_page import PaymentPage
from src.backend.pages.toolshop.postcode_lookup_page import PostcodeLookupPage
from src.backend.pages.toolshop.products_page import ProductsPage
from src.backend.pages.toolshop.users_page import UsersPage
from src.backend.types.toolshop.postcode_lookup_page import FoundAddress
from src.backend.types.toolshop.users_page import AccessToken, TotpSetup
from src.frontend.pages.toolshop.account_page import AccountPage
from src.frontend.pages.toolshop.forgot_password_page import ForgotPasswordPage
from src.frontend.pages.toolshop.home_page import HomePage
from src.frontend.pages.toolshop.invoices_page import InvoicesPage
from src.frontend.pages.toolshop.login_page import LoginPage
from tests.fixtures.cart_builder import CartBuilder
from utilities.integrations.playwright_utils.playwright_api import ApiClient
from utilities.integrations.playwright_utils.playwright_page import BrowserPage
from utilities.totp import TotpGenerator
from utilities.verifications.verify import Verify


@pytest.fixture
def products_page(api: ApiClient) -> ProductsPage:
    """Return the API's products page."""
    return ProductsPage(api)


@pytest.fixture
def cart_page(api: ApiClient) -> CartPage:
    """Return the API's cart page."""
    return CartPage(api)


@pytest.fixture(scope="session")
def cart_builder(api: ApiClient) -> CartBuilder:
    """Make carts with products of a chosen kind. It is shared, so products are listed once."""
    return CartBuilder(ProductsPage(api), CartPage(api))


@pytest.fixture
def payment_page(api: ApiClient) -> PaymentPage:
    """Return the API's payment page."""
    return PaymentPage(api)


@pytest.fixture
def postcode_lookup_page(api: ApiClient) -> PostcodeLookupPage:
    """Return the API's postcode lookup page."""
    return PostcodeLookupPage(api)


@pytest.fixture
def invoices_api_page(api: ApiClient) -> InvoicesApiPage:
    """Return the API's invoices page. The browser's page is ``invoices_page``."""
    return InvoicesApiPage(api)


@pytest.fixture
def guest() -> Guest:
    """Return a guest whom only this test uses."""
    return GuestFactory().build()


@pytest.fixture
def billing_address(postcode_lookup_page: PostcodeLookupPage) -> Address:
    """Return an address that the shop accepts for an order."""
    response = postcode_lookup_page.find(COUNTRY, POSTCODE, HOUSE_NUMBER)
    return Verify.response(response).has_status(200).fits(FoundAddress).as_address()


@pytest.fixture
def users_page(api: ApiClient) -> UsersPage:
    """Return the API's users page."""
    return UsersPage(api)


@pytest.fixture
def account(users_page: UsersPage) -> Account:
    """Register a new account that only this test uses."""
    account = AccountFactory().build()
    Verify.response(users_page.register(account)).has_status(201)
    return account


@pytest.fixture
def session(users_page: UsersPage, account: Account) -> AccessToken:
    """Sign the test's new account in through the API."""
    return Verify.response(users_page.log_in(account)).has_status(200).fits(AccessToken)


@pytest.fixture
def totp_account(users_page: UsersPage, account: Account, session: AccessToken) -> TotpAccount:
    """Turn on TOTP for the test's new account."""
    setup = Verify.response(users_page.set_up_totp(session.access_token)).has_status(200)
    secret = setup.fits(TotpSetup).secret
    verified = users_page.verify_totp(session.access_token, TotpGenerator(secret).code())
    Verify.response(verified).has_status(200)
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
