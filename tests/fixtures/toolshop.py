"""Fixtures for the Toolshop pages."""

from collections.abc import Iterator
from dataclasses import replace

import pytest

from resources.messages import Check
from resources.names import Marker
from resources.test_data.toolshop.cart_page import ORDINARY_ONLY
from resources.test_data.toolshop.category_page import HAND_TOOLS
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
from src.backend.pages.toolshop_api import ToolshopApi
from src.backend.types.toolshop.categories_page import MainCategory
from src.backend.types.toolshop.favorites_page import Favorite
from src.backend.types.toolshop.invoices_page import Invoice
from src.backend.types.toolshop.messages_page import Message
from src.backend.types.toolshop.postcode_lookup_page import FoundAddress
from src.backend.types.toolshop.users_page import AccessToken, Customer, SignedInCustomer, TotpSetup
from src.pages.toolshop.checkout_page import CheckoutPage
from src.pages.toolshop_pages import ToolshopPages
from src.shared.types.environment import Environment
from tests.fixtures.cart_builder import CartBuilder
from tests.fixtures.product_catalog import ProductCatalog
from tests.fixtures.shown_list import ShownList
from utilities.integrations.playwright_utils.playwright_api import ApiClient
from utilities.integrations.playwright_utils.playwright_network import BrowserNetwork
from utilities.integrations.playwright_utils.playwright_page import BrowserPage
from utilities.totp import TotpGenerator
from utilities.verifications.verify import Verify


@pytest.fixture(scope="session")
def toolshop_api(api: ApiClient) -> ToolshopApi:
    """Return the pages of the shop's API."""
    return ToolshopApi(api)


@pytest.fixture
def toolshop(browser_page: BrowserPage) -> ToolshopPages:
    """Return the shop's pages in the test's browser tab, not opened yet. See ``checkout_page``."""
    return ToolshopPages(browser_page)


@pytest.fixture
def product_catalog(toolshop_api: ToolshopApi) -> ProductCatalog:
    """Read whole product lists, through all of their pages."""
    return ProductCatalog(toolshop_api.products)


@pytest.fixture
def shown_list(network: BrowserNetwork) -> ShownList:
    """Compare the product list on the page with the shop's own answer."""
    return ShownList(network)


@pytest.fixture
def hand_tools_category(toolshop_api: ToolshopApi) -> MainCategory:
    """Return the main category Hand Tools, with its subcategories."""
    response = toolshop_api.categories.list_tree()
    tree = Verify.response(response).has_status(200).fits_each(MainCategory)
    (main,) = (category for category in tree if category.slug == HAND_TOOLS)
    return main


@pytest.fixture(scope="session")
def cart_builder(toolshop_api: ToolshopApi) -> CartBuilder:
    """Make carts with products of a chosen kind. It is shared, so products are listed once."""
    return CartBuilder(toolshop_api.products, toolshop_api.cart)


@pytest.fixture
def guest() -> Guest:
    """Return a guest whom only this test uses."""
    return GuestFactory().build()


@pytest.fixture
def billing_address(toolshop_api: ToolshopApi) -> Address:
    """Return an address that the shop accepts for an order."""
    response = toolshop_api.postcode_lookup.find(COUNTRY, POSTCODE, HOUSE_NUMBER)
    return Verify.response(response).has_status(200).fits(FoundAddress).as_address()


@pytest.fixture
def new_account(billing_address: Address) -> Account:
    """Return an account that is not registered yet, with an address that orders accept."""
    return replace(AccountFactory().build(), address=billing_address)


@pytest.fixture
def account(toolshop_api: ToolshopApi) -> Account:
    """Register a new account that only this test uses."""
    account = AccountFactory().build()
    Verify.response(toolshop_api.users.register(account)).has_status(201)
    return account


@pytest.fixture
def session(toolshop_api: ToolshopApi, account: Account) -> AccessToken:
    """Sign the test's new account in through the API."""
    return Verify.response(toolshop_api.users.log_in(account)).has_status(200).fits(AccessToken)


@pytest.fixture
def customer(toolshop_api: ToolshopApi, account: Account, session: AccessToken) -> SignedInCustomer:
    """Return the test's new account with its ID and session. Its data is what others try to reach.

    It is the customer of ``signed_in`` too.
    """
    own = (
        Verify.response(toolshop_api.users.me(session.access_token)).has_status(200).fits(Customer)
    )
    return SignedInCustomer(id=own.id, account=account, token=session.access_token)


@pytest.fixture
def other_customer(toolshop_api: ToolshopApi) -> SignedInCustomer:
    """Register and sign in a second new customer, who owns nothing."""
    account = AccountFactory().build()
    new = Verify.response(toolshop_api.users.register(account)).has_status(201).fits(Customer)
    session = Verify.response(toolshop_api.users.log_in(account)).has_status(200).fits(AccessToken)
    return SignedInCustomer(id=new.id, account=account, token=session.access_token)


@pytest.fixture
def favorite(
    toolshop_api: ToolshopApi, cart_builder: CartBuilder, customer: SignedInCustomer
) -> Favorite:
    """Add a product to the favourites of the test's customer."""
    (product,) = cart_builder.products(ProductKind.ORDINARY)
    added = toolshop_api.favorites.add(product.id, customer.token)
    return Verify.response(added).has_status(201).fits(Favorite)


@pytest.fixture
def message(toolshop_api: ToolshopApi, customer: SignedInCustomer) -> Message:
    """Send a message with a unique text as the test's customer. It cannot be deleted."""
    sent = toolshop_api.messages.send(ContactMessageFactory().build(), customer.token)
    return Verify.response(sent).has_status(200).fits(Message)


@pytest.fixture
def order(cart_builder: CartBuilder, billing_address: Address) -> Order:
    """Return an order of a new cart with ordinary products, not placed yet."""
    cart = cart_builder.fill(ORDINARY_ONLY)
    return Order(cart_id=cart.id, address=billing_address, payment=CASH_ON_DELIVERY)


@pytest.fixture
def invoice(toolshop_api: ToolshopApi, order: Order, customer: SignedInCustomer) -> Invoice:
    """Place the order as the test's customer. An order cannot be deleted."""
    placed = toolshop_api.invoices.place_order(order, customer.token)
    return Verify.response(placed).is_successful().fits(Invoice)


@pytest.fixture
def totp_account(toolshop_api: ToolshopApi, account: Account, session: AccessToken) -> TotpAccount:
    """Turn on TOTP for the test's new account."""
    setup = Verify.response(toolshop_api.users.set_up_totp(session.access_token)).has_status(200)
    secret = setup.fits(TotpSetup).secret
    verified = toolshop_api.users.verify_totp(session.access_token, TotpGenerator(secret).code())
    Verify.response(verified).has_status(200)
    return TotpAccount(account=account, secret=secret)


@pytest.fixture
def signed_in(toolshop: ToolshopPages, session: AccessToken) -> None:
    """Give the browser the session of the test's new account. The next page opened uses it."""
    toolshop.login.open()
    toolshop.login.use_session(session.access_token)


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
    """Return the shop's checkout page, not opened yet, and guarded against real orders.

    It is not part of ``toolshop``, where a test could use it without the guard.
    """
    return CheckoutPage(browser_page)
