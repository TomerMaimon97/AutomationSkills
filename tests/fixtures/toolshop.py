"""Fixtures for the Toolshop pages."""

from collections.abc import Iterator
from dataclasses import replace

import pytest

from resources.messages import Check
from resources.names import Marker
from resources.test_data.toolshop.cart_page import ORDINARY_ONLY
from resources.test_data.toolshop.checkout_page import ALLOWED_CHANGES
from resources.test_data.toolshop.contact_page import ContactMessageFactory
from resources.test_data.toolshop.invoices_page import (
    COUNTRY,
    HOUSE_NUMBER,
    POSTCODE,
    GuestFactory,
)
from resources.test_data.toolshop.payment_page import CASH_ON_DELIVERY
from resources.test_data.toolshop.users_page import AccountFactory
from resources.types.toolshop.invoices_page import Guest, Order
from resources.types.toolshop.products_page import ProductKind
from resources.types.toolshop.users_page import Account, Address, TotpAccount
from src.backend.pages.toolshop.cart_page import CartPage
from src.backend.pages.toolshop.categories_page import CategoriesPage
from src.backend.pages.toolshop.favorites_page import FavoritesPage
from src.backend.pages.toolshop.invoices_page import InvoicesPage as InvoicesApiPage
from src.backend.pages.toolshop.messages_page import MessagesPage
from src.backend.pages.toolshop.payment_page import PaymentPage
from src.backend.pages.toolshop.postcode_lookup_page import PostcodeLookupPage
from src.backend.pages.toolshop.products_page import ProductsPage
from src.backend.pages.toolshop.users_page import UsersPage
from src.backend.types.toolshop.favorites_page import Favorite
from src.backend.types.toolshop.invoices_page import Invoice
from src.backend.types.toolshop.messages_page import Message
from src.backend.types.toolshop.postcode_lookup_page import FoundAddress
from src.backend.types.toolshop.users_page import AccessToken, Customer, SignedInCustomer, TotpSetup
from src.pages.toolshop.account_page import AccountPage
from src.pages.toolshop.checkout_page import CheckoutPage
from src.pages.toolshop.contact_page import ContactPage
from src.pages.toolshop.favorites_page import FavoritesPage as FavoritesUiPage
from src.pages.toolshop.forgot_password_page import ForgotPasswordPage
from src.pages.toolshop.home_page import HomePage
from src.pages.toolshop.invoice_page import InvoicePage
from src.pages.toolshop.invoices_page import InvoicesPage
from src.pages.toolshop.login_page import LoginPage
from src.pages.toolshop.messages_page import MessagesPage as MessagesUiPage
from src.pages.toolshop.product_page import ProductPage
from src.pages.toolshop.profile_page import ProfilePage
from src.pages.toolshop.register_page import RegisterPage
from src.shared.types.environment import Environment
from tests.fixtures.cart_builder import CartBuilder
from tests.fixtures.product_catalog import ProductCatalog
from utilities.integrations.playwright_utils.playwright_api import ApiClient
from utilities.integrations.playwright_utils.playwright_network import BrowserNetwork
from utilities.integrations.playwright_utils.playwright_page import BrowserPage
from utilities.totp import TotpGenerator
from utilities.verifications.verify import Verify


@pytest.fixture
def products_page(api: ApiClient) -> ProductsPage:
    """Return the API's products page."""
    return ProductsPage(api)


@pytest.fixture
def product_catalog(products_page: ProductsPage) -> ProductCatalog:
    """Read whole product lists, through all of their pages."""
    return ProductCatalog(products_page)


@pytest.fixture
def categories_page(api: ApiClient) -> CategoriesPage:
    """Return the API's categories page."""
    return CategoriesPage(api)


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
def favorites_page(api: ApiClient) -> FavoritesPage:
    """Return the API's favourites page."""
    return FavoritesPage(api)


@pytest.fixture
def messages_page(api: ApiClient) -> MessagesPage:
    """Return the API's messages page."""
    return MessagesPage(api)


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
def new_account(billing_address: Address) -> Account:
    """Return an account that is not registered yet, with an address that orders accept."""
    return replace(AccountFactory().build(), address=billing_address)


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
def customer(users_page: UsersPage, account: Account, session: AccessToken) -> SignedInCustomer:
    """Return the test's new account with its ID and session. Its data is what others try to reach.

    It is the customer of ``signed_in_account_page`` too.
    """
    own = Verify.response(users_page.me(session.access_token)).has_status(200).fits(Customer)
    return SignedInCustomer(id=own.id, account=account, token=session.access_token)


@pytest.fixture
def other_customer(users_page: UsersPage) -> SignedInCustomer:
    """Register and sign in a second new customer, who owns nothing."""
    account = AccountFactory().build()
    new = Verify.response(users_page.register(account)).has_status(201).fits(Customer)
    session = Verify.response(users_page.log_in(account)).has_status(200).fits(AccessToken)
    return SignedInCustomer(id=new.id, account=account, token=session.access_token)


@pytest.fixture
def favorite(
    favorites_page: FavoritesPage, cart_builder: CartBuilder, customer: SignedInCustomer
) -> Favorite:
    """Add a product to the favourites of the test's customer."""
    (product,) = cart_builder.products(ProductKind.ORDINARY)
    added = favorites_page.add(product.id, customer.token)
    return Verify.response(added).has_status(201).fits(Favorite)


@pytest.fixture
def message(messages_page: MessagesPage, customer: SignedInCustomer) -> Message:
    """Send a message with a unique text as the test's customer. It cannot be deleted."""
    sent = messages_page.send(ContactMessageFactory().build(), customer.token)
    return Verify.response(sent).has_status(200).fits(Message)


@pytest.fixture
def order(cart_builder: CartBuilder, billing_address: Address) -> Order:
    """Return an order of a new cart with ordinary products, not placed yet."""
    cart = cart_builder.fill(ORDINARY_ONLY)
    return Order(cart_id=cart.id, address=billing_address, payment=CASH_ON_DELIVERY)


@pytest.fixture
def invoice(
    invoices_api_page: InvoicesApiPage, order: Order, customer: SignedInCustomer
) -> Invoice:
    """Place the order as the test's customer. An order cannot be deleted."""
    placed = invoices_api_page.place_order(order, customer.token)
    return Verify.response(placed).is_successful().fits(Invoice)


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
def register_page(browser_page: BrowserPage) -> RegisterPage:
    """Return the shop's register page, not opened yet."""
    return RegisterPage(browser_page)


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
def signed_in(login_page: LoginPage, session: AccessToken) -> None:
    """Give the browser the session of the test's new account. The next page opened uses it."""
    login_page.open()
    login_page.use_session(session.access_token)


@pytest.fixture
def profile_page(browser_page: BrowserPage) -> ProfilePage:
    """Return the shop's profile page, not opened yet."""
    return ProfilePage(browser_page)


@pytest.fixture
def favorites_ui_page(browser_page: BrowserPage) -> FavoritesUiPage:
    """Return the shop's favourites page, not opened yet. The API's is ``favorites_page``."""
    return FavoritesUiPage(browser_page)


@pytest.fixture
def messages_ui_page(browser_page: BrowserPage) -> MessagesUiPage:
    """Return the shop's messages page, not opened yet. The API's is ``messages_page``."""
    return MessagesUiPage(browser_page)


@pytest.fixture
def contact_page(browser_page: BrowserPage) -> ContactPage:
    """Return the shop's contact page, not opened yet."""
    return ContactPage(browser_page)


@pytest.fixture
def invoices_page(browser_page: BrowserPage) -> InvoicesPage:
    """Return the shop's invoices page, not opened yet."""
    return InvoicesPage(browser_page)


@pytest.fixture
def invoice_page(browser_page: BrowserPage) -> InvoicePage:
    """Return the shop's page of one invoice, not opened yet."""
    return InvoicePage(browser_page)


@pytest.fixture
def product_page(browser_page: BrowserPage) -> ProductPage:
    """Return the shop's page of one product, not opened yet."""
    return ProductPage(browser_page)


@pytest.fixture
def order_guard(
    request: pytest.FixtureRequest, network: BrowserNetwork, environment: Environment
) -> Iterator[None]:
    """Let tests that may run on a public site change only their own cart, and nothing else.

    Every other request that could change something, such as an order, is stopped and fails the
    test. A mock of the test answers before this guard. Only ``private_only`` tests are free.
    """
    if request.node.get_closest_marker(Marker.PRIVATE_ONLY) is not None:
        yield
        return
    stopped = network.allow_only(ALLOWED_CHANGES, environment)
    yield
    Verify.value(stopped, Check.STOPPED_CHANGES).equals([])


@pytest.fixture
def checkout_page(browser_page: BrowserPage, order_guard: None) -> CheckoutPage:  # noqa: ARG001
    """Return the shop's checkout page, not opened yet, and guarded against real orders."""
    return CheckoutPage(browser_page)
